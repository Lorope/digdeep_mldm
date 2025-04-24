% Params
:- aleph_set(verbosity, 0).
:- aleph_set(i,2).


% Modes
:- modeh(1,illegal(+int,+int,+int,+int,+int,+int)).
:- modeb(*,lt(+int,+int)).
:- modeb(*,adj(+int,+int)).


% Determinations
:- determination(illegal/6, adj/2).
:- determination(illegal/6, lt/2).