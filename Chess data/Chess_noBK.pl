%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
%Module Loading Starts
:- use_module(aleph_original).
:- if(current_predicate(use_rendering/1)).
:- use_rendering(prolog).
:- endif.
:- aleph.
:-style_check(-discontiguous).
%Module Loading ends
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

%%%%%%%%%%%%%%%%%%% To avoid error message %%%%%%%%%%%%%%%%%%%%
%:- multifile lt/2.
%:- multifile adj/2.

:- aleph_set(i,2).

% Type of aleph search
%:- aleph_set(search, rls).

% Set allowance for noise
%:- set(noise,0.3).

%%%%%%%%%%%%%%%%%%%%%%% Mode Declarations %%%%%%%%%%%%%%%%%%%%%
% Rules will take the form of relative positions

:- modeh(1,illegal(+int,+int,+int,+int,+int,+int)).
%:- modeb(*,lt(+int,+int)).
%:- modeb(*,adj(+int,+int)).

%%%%%%%%%%%%%%%%%%%%%%%% Determinations %%%%%%%%%%%%%%%%%%%%%%%
% Telling Aleph which background predicates can help define 'illegal/6' (none in this case)
%:- determination(illegal/6, adj/2).
%:- determination(illegal/6, lt/2).

%%%%%%%%%%%%%%%%%%%%% Background Knowledge %%%%%%%%%%%%%%%%%%%%
% empty