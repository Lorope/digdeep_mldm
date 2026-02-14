import numpy as np
import pickle
import shutil
import time
import os
import random
import string
from pyswip import Prolog
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix
from sklearn.base import BaseEstimator, TransformerMixin, ClassifierMixin
import glob
import re
from collections import Counter
from itertools import combinations
import pandas as pd
import os
import sys
import contextlib
import tempfile
from IPython.utils.io import capture_output
import copy
import warnings

# Used to mute the output of aleph (because ":- aleph_set(verbose, 0)." didn't work.
@contextlib.contextmanager
def completely_silent():
    with tempfile.TemporaryFile() as fnull:
        saved_stdout_fd = os.dup(1)
        saved_stderr_fd = os.dup(2)
        os.dup2(fnull.fileno(), 1)
        os.dup2(fnull.fileno(), 2)

        with capture_output():
            try:
                yield
            finally:
                os.dup2(saved_stdout_fd, 1)
                os.dup2(saved_stderr_fd, 2)
                os.close(saved_stdout_fd)
                os.close(saved_stderr_fd)


def read_file(file_name):
    """
    Read example or BK file and return list of examples or statements
    """
    file_1 = open(file_name, 'r')
    lines = file_1.readlines()
    list_1 = []
    for eachline in lines:
        line_1 = eachline.strip()
        if line_1 and line_1[0] != "%":
            list_1.append(line_1)
    file_1.close()
    return list_1



class AlephClassifier(BaseEstimator, ClassifierMixin):
    def __init__(self, settings=[], bk_file="", eval_function="coverage", search_strategy="bf", silent=True):
        self.settings=settings
        self.bk_file=bk_file
        self.eval_function = eval_function if eval_function in ["coverage", "compression", "posonly", "pbayes", "accuracy", "laplace", "auto_m", "mestimate", "entropy", "gini", "sd", "wracc"] else "coverage"
        self.search_strategy = search_strategy if search_strategy in ["bf", "df", "heuristic", "ibs", "ils", "rls", "scs", "id", "ic", "ar"] else "bf"
        self.silent = silent  # Whether to print prolog output in cell

        self.prolog = Prolog()


        # Remove all theory files leftover from previous runs if possible
        files_to_delete = glob.glob("theory*.txt")
        for file in files_to_delete:
            try:
                os.remove(file)
            except:
                pass

        # Load in the aleph module
        self.aleph_load = """
:- use_module(aleph_original).
:- if(current_predicate(use_rendering/1)).
:- use_rendering(prolog).
:- endif.
:- aleph.
:- style_check(-discontiguous).
"""
        self.params = f"""
:- aleph_set(evalfn, {self.eval_function}).
:- aleph_set(search, {self.search_strategy}).
"""

    
    def _parse_theory(self, file="theory.txt"):
        """
        Convert output of aleph theory into a list
        """
        
        theory = []
        buffer = ""
        with open(file, "r") as f:
            for line in f:
                line = line.strip()
                buffer += line
                if line.endswith("."):
                    theory.append(buffer)
                    buffer=""
        return theory
    

    def _retract_all(self):
        """
        Retract all previous hypotheses, BK and examples
        """
        _ = list(self.prolog.query("retractall(illegal(_,_,_,_,_,_))"))
        # clear out existing examples
        # _ = list(self.prolog.query("aleph:noset"))
        _ = list(self.prolog.query("abolish(adj/2)"))
        _ = list(self.prolog.query("abolish(lt/2)"))

        return self
    
    def _load_module_and_settings(self, temp_file, program_name):
        # Define a program first (to load info into only that program)
        # with open(temp_file, "w") as f:
        #     f.write(f":- set({program_name}).\n\n")
        
        # Add module loading, parameters, and settings
        with open(temp_file, "w") as f:
            f.write(self.aleph_load)
            f.write(self.params)
            if len(self.settings)!=0:
                f.write(self.settings)

        # Add background knowledge if it exists
        bk = read_file(self.bk_file)
        if len(bk) != 0:
            with open(self.bk_file, "r") as source, open(temp_file, "a") as dest:
                for line in source:
                    if not line.startswith("%"):
                        dest.write(line)
        return self

    def _underscore_singletons(self, prolog_rule):
        """
        Fix format of hypothesis such that variables that only appear once in a clause (singletons) are preceded by underscore.
        """
        var_pattern = re.compile(r'\b([A-Z_][A-Za-z0-9_]*)\b')
    
        # Extract variables
        all_vars = var_pattern.findall(prolog_rule)
    
        # Count each variable
        counts = Counter(all_vars)
    
        # Variables that appear only once and don't already start with an underscore
        singletons = {v for v, c in counts.items() if c == 1 and not v.startswith('_')}
    
        # Replace each singleton with _Var
        for singleton in sorted(singletons, key=len, reverse=True):
            prolog_rule = re.sub(rf'\b{singleton}\b', f'_{singleton}', prolog_rule)
    
        return prolog_rule

    
    def fit(self, X=[], y=[]):
        """
        Generate a hypothesis and store as self.hypothesis
        Input is examples parsed into list
        """
        # Mute pipeline fit warning
        # warnings.simplefilter("ignore", category=FutureWarning)
        
        # initialize a random program name to avoid loading conflicts
        self.program_name = ''.join(random.choices(string.ascii_lowercase, k=10))

        # Separate the pos and neg examples
        self.pos = [example for example, label in zip(X, y) if label == 1]
        self.neg = [example for example, label in zip(X, y) if label == 0]

        # Combine everything and load it in with one consult (module load, settings, bg, pos and neg)
        temp_file = f"temp_fit_{self.program_name}.pl"

        self._load_module_and_settings(temp_file, self.program_name)

        # Add examples
        with open(temp_file, 'a') as f:
            # Write positive examples
            f.write("\n\n:-begin_in_pos.\n\n")
            for i, line in enumerate(self.pos):
                f.write(line+"\n")
            f.write(":-end_in_pos.\n\n")

            # Write negative examples
            f.write("\n\n:-begin_in_neg.\n\n")
            for i, line in enumerate(self.neg):
                f.write(line+"\n")
            f.write(":-end_in_neg.")


        # Consult temporary aggregated file
        self.prolog.consult(temp_file)
        os.remove(temp_file)

        if self.silent:
            with completely_silent():
                _ = list(self.prolog.query(f"induce({self.program_name})"))
                
        else:
            _ = list(self.prolog.query(f"induce({self.program_name})"))

        temp_theory_file = f"theory_{self.program_name}.txt"
        _ = list(self.prolog.query("aleph:write_rules('"+temp_theory_file+f"',{self.program_name})"))
        self.theory_ = self._parse_theory(temp_theory_file)
        self.theory = self.theory_

        # Clean slate
        if self.silent:
            with completely_silent():
                self._retract_all()
        else:
            self._retract_all()

        return self

    

    def predict(self, X):
        # Mute pipeline fit warning
        warnings.simplefilter("ignore", category=FutureWarning)
        
        # Clean slate
        if self.silent:
            with completely_silent():
                self._retract_all()
        else:
            self._retract_all()
        
        # Create then consult a new file with hypothesis added
        temp_file = f"temp_predict_{self.program_name}.pl"
        
        self._load_module_and_settings(temp_file, self.program_name)
        
        with open(temp_file, 'a') as f:
            # Write theory
            for line in self.theory_:
                clean_line = self._underscore_singletons(line)
                f.write("\n"+clean_line)

        self.prolog.consult(temp_file)
        os.remove(temp_file)
        
        predictions = []
        for example in X:
            if self.silent:
                with completely_silent():
                    a = list(self.prolog.query(example))    # Returns a list of len() equal to the number of clauses that cover the example

            else:
                a = list(self.prolog.query(example))
                
            # Covered by hypothesis:
            if len(a)>0:
                predictions.append(1)   # illegal
            # Not covered by hypothesis:
            else:
                predictions.append(0)   # not illegal
        
        return predictions
    

    def score(self, X, y):
        preds = self.predict(X)
        return accuracy_score(y, preds)
        
        


class TabularTransformer(BaseEstimator, TransformerMixin):
    def __init__(self, bk=False, X_columns=[]):
        self.bk = bk
        self.X_columns = X_columns
    
    def _parse_list(self, X_list):#, y_list):
        """
        Parse a list of strings containing examples and extract features.
        """
        data = []
        for i, line in enumerate(X_list):
            # Extract numbers inside parentheses using regex
            match = re.search(r'illegal\((.*?)\)', line)
            if match:
                # Split the numbers by commas and convert to integers
                values = list(map(int, match.group(1).split(',')))
                # Append the values
                data.append(values)
                
                # # Append the values along with the label
                # data.append(values+[y_list[i]])
        return data
    

    def _add_BK(self, df, X_columns):
        '''
        Add background knowledge to a dataframe using adjacency and lesser-than features
        '''
        df_bk = df.copy()

        # List of all possible row-column pairs between pieces
        column_pairs = list(combinations(X_columns, 2))

        for col1, col2 in column_pairs:
            x1 = df[col1].values
            x2 = df[col2].values

            # adj equivalent
            adj_feature = np.abs(x1 - x2) <= 1
            df_bk[f'adj_{col1}_{col2}'] = adj_feature

            # lt equivalent
            lt_feature = x1 < x2
            df_bk[f'lt_{col1}_{col2}'] = lt_feature

        # One-hot encoding
        df_bk = pd.get_dummies(df_bk, columns=X_columns)
        # print("DEBUGGING: num cols =", len(df_bk.columns))

        return df_bk
    
    
    def fit(self, X, y=None):
        # Do nothing      
        return self

    def transform(self, X):
        """
        Transform depending on whether or not you include BK
        """
        self.data = self._parse_list(X)
        X_tabular = pd.DataFrame(self.data, columns=self.X_columns)
        
        if self.bk:
            # Prepare data with background knowledge
            X_out = self._add_BK(X_tabular, self.X_columns)

        else:
            # No background knowledge
            X_out = pd.get_dummies(X_tabular, columns = self.X_columns)
        
        return X_out









# DEBUGGING BEGIN
# query_string = "illegal(_, _, _, _, _, _)."

# debug = list(self.prolog.query("current_predicate(Name/Arity)."))
# debug = [p for p in debug if p.get('Arity') == 6]
# print(debug)

# print(list(self.prolog.query("aleph:noset(M)")))
# _ = list(self.prolog.query("program_name:retractall(illegal(_,_,_,_,_,_))"))

# print(list(self.prolog.query("user:listing(illegal/6)")))
# print("\n\nBREAK\n\n")
# print(list(self.prolog.query("clause(prolog:example(Pos, illegal(A,B,C,D,E,F), W), Body)")))
# print(list(self.prolog.query("current_predicate(M:illegal/6)")))
# print(list(self.prolog.query("program_name(P)")))


# print(list(self.prolog.query("aleph:show(pos)")))
# query_string = "illegal(A, B, C, D, E, F)."
# # query_string = "illegal(_, _, _, _, _, _)."

# loaded_examples = list(self.prolog.query(query_string))
# print(loaded_examples)

# _ = list(self.prolog.query("aleph:read_all(train)"))
# print(list(self.prolog.query("aleph:show(train_pos)")))

# DEBUGGING END