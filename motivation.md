# Why I keep this repo

I am a computer science student in Vadodara, and I build agent-based models with Mesa for my own
work. Most of what I know about Mesa's internals I learned by hitting something odd in a model and
then having to find out whether the oddity was mine or the library's.

This repo is where those questions go. A question only counts as answered here when a run answers
it: a model small enough to read in one sitting, the output pasted next to it, and a test that
holds the answer in place. If I cannot produce the output, the question stays open and I say so.

What I want out of it:

- to know how Mesa's clock, event queue and recorders behave in practice, not how they read in a
  docstring
- to be able to say "here is the model, here is the output, here is the commit" whenever I report
  something about Mesa
- to get better at writing a reproduction that someone else can run in a minute

Two of the four folders come out of open Mesa work: the stop case in `run-lifecycle` is the bug
behind mesa#4711 that mesa#5024 fixes, and `states` checks the crossing cases in mesa#5018 and
mesa#5045. The rest is behaviour I needed to understand for my own models.
