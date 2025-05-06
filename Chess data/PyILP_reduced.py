import numpy as np
import pickle
import shutil
from texttable import Texttable
import time
import os
import random
from pyswip import Prolog
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix



def read_example(file_name):
    file_1 = open(file_name, 'r')
    lines = file_1.readlines()
    list_1 = []
    for eachline in lines:
        line_1 = eachline.strip()
        if line_1 and line_1[0] != "%":
            list_1.append(line_1)
    file_1.close()
    return list_1




def learn_theory_aleph(file_name):
    prolog = Prolog()
    program_name = file_name[:-3]
    prolog.consult(file_name)
    print("Retracting...")
    prolog.query('retractall(illegal(_,_,_,_,_,_))')
    prolog.query('retractall(lt(_,_))')
    prolog.query('retractall(adj(_,_))')
    a = list(prolog.query("induce(program_name)"))
    b = list(prolog.query("aleph:write_rules('theory.txt',program_name)"))




def generate_theory_aleph(file_name):
    f = open("theory.txt")
    theory = []
    for line in f.read().splitlines():
        theory.append(line)
    flag_1 = "true"
    string = ""
    hypo = []
    for i in theory:
        if flag_1 == "true":
            if i[-1] == ".":
                string = string + i
                hypo.append(string)
                string = ""
            else:
                string = string + i
    return hypo




def prolog_predict(theory, file_1, pos, neg, new_kernel=False):
    if new_kernel:
        prolog = Prolog()
        prolog.consult(file_1)
    
    file_2 = "copy_bk.pl"
    shutil.copyfile(file_1, file_2)
    file_object = open(file_2, 'a')

    for j in theory:
        j = j.replace("&", ",")
        if j[-1] != ".":
            file_object.write(j + ".")
            file_object.write("\n")
    file_object.close()
    
    prolog = Prolog()
    prolog.consult(file_2)

    predictions = []

    for k in pos:
        a = list(prolog.query(k))
        if len(a) > 0:
            predictions.append(1)
        else:
            predictions.append(0)

    for l in neg:
        b = list(prolog.query(l))
        if len(b) <= 0:
            predictions.append(0)
        else:
            predictions.append(1)
    
    os.remove(file_2)
    
    return predictions





def aleph(aleph_bk, pos_fold_ex, neg_fold_ex, settings):
    aleph_swipl = [":- use_module(aleph).", ":- if(current_predicate(use_rendering/1)).",
                   ":- use_rendering(prolog).", ":- endif.", ":- aleph.",
                   ":-style_check(-discontiguous)."]

    temp_file = "aleph_bk_1.pl"
    if type(settings) == list:
        file_1 = open(temp_file, 'w')
        file_2 = open(aleph_bk, 'r')
        for line in file_2.readlines():
            file_1.write(line)
            # file_1.write("\n")
        file_1.write("\n:-begin_in_pos.\n")
        for i in pos_fold_ex:
            file_1.write("\n" + str(i))
        file_1.write("\n:-end_in_pos.\n")
        file_1.write("\n:-begin_in_neg.\n")
        for i in neg_fold_ex:
            file_1.write("\n" + str(i))
        file_1.write("\n:-end_in_neg.")
        file_1.close()
        file_2.close()
    else:
        file_1 = open(temp_file, 'w')
        for i in aleph_swipl:
            file_1.write(i + "\n")

        file_2 = open(settings, 'r')
        for line in file_2.readlines():
            file_1.write(line)
            # file_1.write("\n")
        file_2.close()

        file_1.write("\n:-begin_bg.\n")
        file_3 = open(aleph_bk, 'r')
        for line in file_3.readlines():
            file_1.write(line)
            # file_1.write("\n")
        file_1.write("\n:-end_bg.\n")
        file_3.close()
        file_1.write("\n:-begin_in_pos.\n")
        for i in pos_fold_ex:
            file_1.write("\n" + str(i))
        file_1.write("\n:-end_in_pos.\n")
        file_1.write("\n:-begin_in_neg.\n")
        for i in neg_fold_ex:
            file_1.write("\n" + str(i))
        file_1.write("\n:-end_in_neg.\n")
        file_1.close()

    learn_theory_aleph(temp_file)
    theory = generate_theory_aleph(temp_file)
    # os.remove(temp_file)
    return theory





def aleph_learn(file="BK.pl", positive_example="pos_example.f",
                negative_example="neg_example.n", shuffle=True, settings=[], random_seed=0):
    start_time = time.time()
    
    if type(positive_example) == list:
        positive_example_ids = positive_example
    else:
        positive_example_ids = read_example(positive_example)
    if type(negative_example) == list:
        negative_example_ids = negative_example
    else:
        negative_example_ids = read_example(negative_example)

    if shuffle == True:
        random.seed(random_seed)
        random.shuffle(positive_example_ids)
        random.shuffle(negative_example_ids)
    
    H_2 = aleph(file, positive_example_ids, negative_example_ids, settings)
    aleph_learn_time = time.time() - start_time
    
    return H_2




def aleph_metrics(y_true, y_pred):
    """
    Compute and return a dictionary of relevant metrics for classification.

    Parameters:
    - y_true: List or array of true labels.
    - y_pred: List or array of predicted labels.

    Returns:
    - metrics: Dictionary containing accuracy, precision, recall, F1-score, ROC-AUC, and confusion matrix.
    """
    assert len(y_true) == len(y_pred), "Length of true and predicted labels must match."

    metrics = {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred, zero_division=0),
        "recall": recall_score(y_true, y_pred, zero_division=0),  # Recall is the same as sensitivity
        "f1_score": f1_score(y_true, y_pred, zero_division=0),
        "roc_auc": roc_auc_score(y_true, y_pred) if len(set(y_true)) > 1 else None,  # Handle single-class case
        "confusion_matrix": confusion_matrix(y_true, y_pred).tolist()  # Convert to list for easier handling
    }
    return metrics





def aleph_K_fold_split(n_folds, pos, neg, test_size, random_seed=0):
    random.seed(random_seed)
    # Shuffle the data
    random.shuffle(pos)
    random.shuffle(neg)

    # Split the data into train and test sets
    n_pos_test = int(test_size*len(pos))
    n_neg_test = int(test_size*len(neg))

    pos_train, pos_test = pos[n_pos_test:], pos[:n_pos_test]
    neg_train, neg_test = neg[n_neg_test:], neg[:n_neg_test]

    # Create a dictionary to hold the data for testing data and each fold
    data_segmented = {}
    if test_size > 0:
        data_segmented['pos_test'] = pos_test
        data_segmented['neg_test'] = neg_test

    for f in range(1, n_folds+1):
        fold_pos = pos_train[f::n_folds]
        fold_neg = neg_train[f::n_folds]
        data_segmented[f'pos_fold_{f}'] = fold_pos
        data_segmented[f'neg_fold_{f}'] = fold_neg

    return data_segmented




def display_summary_statistics(results, n_folds):
    print("\nSummary statistics:")
    for metric in ['accuracy', 'precision', 'recall', 'f1_score', 'roc_auc']:
        mean = sum([results[f"fold_{f}"]['metrics'][metric] for f in range(1, n_folds + 1)]) / n_folds
        std = (sum([(results[f"fold_{f}"]['metrics'][metric] - mean) ** 2 for f in range(1, n_folds + 1)]) / n_folds) ** 0.5
        print(f"{metric.capitalize()} - Mean: {mean}, Std: {std}")




def aleph_cross_val(file, data_segmented, shuffle=True, settings=[], verbose=False, random_seed=0):
    '''
    For each model trained on a fold, return the predictions, hypothesis, and metrics.
    '''

    results = {}

    n_folds = int(len(data_segmented) / 2) if 'pos_test' not in data_segmented else (len(data_segmented) - 2) // 2

    for f in range(1, n_folds + 1):
        
        # Validation data for the current fold
        val_pos = data_segmented[f'pos_fold_{f}']
        val_neg = data_segmented[f'neg_fold_{f}']
        
        # Combine the validation target data into a single list
        y_true = [1]*len(val_pos) + [0]*len(val_neg)

        # Training data is everything except the current fold
        train_pos = []
        train_neg = []
        for i in range(1, n_folds + 1):
            if i != f:
                train_pos.extend(data_segmented[f'pos_fold_{i}'])
                train_neg.extend(data_segmented[f'neg_fold_{i}'])

        # Train model
        hypothesis = aleph_learn(
            file=file,
            positive_example=train_pos,
            negative_example=train_neg,
            shuffle=shuffle,
            settings=settings,
            random_seed=random_seed
            )
        
        # Collect hypothesis, ground_truth, predictions, and metrics for each fold
        y_pred = prolog_predict(theory=hypothesis, file_1=file, pos=val_pos, neg=val_neg)
        metrics = aleph_metrics(y_true, y_pred)

        results[f"fold_{f}"] = {'hypothesis': hypothesis,
                                'ground_truth':y_true,
                                'predictions': y_pred,
                                'metrics': metrics}

        if verbose:
            print(f"Model {f}: {hypothesis}")
            print(f"Accuracy: {metrics['accuracy']}")
            print(f"Recall: {metrics['recall']}")


    # Calculate and display mean and std for each metric
    display_summary_statistics(results, n_folds)

    return results




def save_CV_results_and_hypothesis(results, results_file):
    '''
    Save the results and combined hypothesis to files.
    '''
    with open(results_file, 'wb') as rf:
        pickle.dump(results, rf)

    print(f"Results saved to {results_file}")




def load_CV_results_and_hypothesis(results_file):
    """
    Load results and combined_hypothesis from files.
    """
    with open(results_file, 'rb') as rf:
        results = pickle.load(rf)
    print(f"Results loaded from {results_file}")

    # Display the loaded results
    n_folds = len(results)

    for f in range(1, n_folds + 1):
        print("Model {}: {}".format(f, results[f"fold_{f}"]['hypothesis']))
        print("Accuracy: {}".format(results[f"fold_{f}"]['metrics']['accuracy']))
    
    display_summary_statistics(results, n_folds)

    return results