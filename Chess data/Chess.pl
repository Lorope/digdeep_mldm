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

%%%%%%%%%%%%%%%%%%%%%%% Mode Declarations %%%%%%%%%%%%%%%%%%%%%
% Rules will take the form of relative positions

:- modeh(1,illegal(+int,+int,+int,+int,+int,+int)).
:- modeb(*,lt(+int,+int)).
:- modeb(*,adj(+int,+int)).


%%%%%%%%%%%%%%%%%%%%%%%% Determinations %%%%%%%%%%%%%%%%%%%%%%%
% Telling Aleph which background predicates can help define 'illegal/6'
:- determination(illegal/6, adj/2).
:- determination(illegal/6, lt/2).


%%%%%%%%%%%%%%%%%%%%% Background Knowledge %%%%%%%%%%%%%%%%%%%%

:-begin_bg.

% lt = less than
% <(R/C, R/C)
lt(0,1).
lt(0,2).
lt(0,3).
lt(0,4).
lt(0,5).
lt(0,6).
lt(0,7).
lt(1,2).
lt(1,3).
lt(1,4).
lt(1,5).
lt(1,6).
lt(1,7).
lt(2,3).
lt(2,4).
lt(2,5).
lt(2,6).
lt(2,7).
lt(3,4).
lt(3,5).
lt(3,6).
lt(3,7).
lt(4,5).
lt(4,6).
lt(4,7).
lt(5,6).
lt(5,7).
lt(6,7).

% adj = adjacent
% adj(R/C,R/C)
adj(0,0).
adj(1,1).
adj(2,2).
adj(3,3).
adj(4,4).
adj(5,5).
adj(6,6).
adj(7,7).
adj(0,1).
adj(1,2).
adj(2,3).
adj(3,4).
adj(4,5).
adj(5,6).
adj(6,7).
adj(7,6).
adj(6,5).
adj(5,4).
adj(4,3).
adj(3,2).
adj(2,1).
adj(1,0).
:- end_bg.