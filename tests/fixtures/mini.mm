$( Test fixture for se-math-ops. Written for these tests, not excerpted from
   set.mm. It follows set.mm comment conventions so that section headers,
   credits, bibliography tags and cross-references can be exercised. $)

$c ( ) -> wff |- $.
$v ph ps ch $.

$(
###############################################################################
  PROPOSITIONAL FRAGMENT
###############################################################################
$)

wph $f wff ph $.
wps $f wff ps $.
wch $f wff ch $.

$( Implication is a well-formed formula.  (Contributed by Tester One,
   1-Jan-2001.) $)
wi $a wff ( ph -> ps ) $.

$(
=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
  Axioms
=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
$)

$( Axiom of simplification [Lukasiewicz] p. 1.  See also ~ mp .
   (Contributed by TO, 2-Feb-2002.) $)
ax-1 $a |- ( ph -> ( ps -> ph ) ) $.

${
  mp.min $e |- ph $.
  mp.maj $e |- ( ph -> ps ) $.
  $( Modus ponens.  (Contributed by TO, 3-Mar-2003.)  (Revised by Second
     Person and Third Person, 4-Apr-2014.) $)
  mp $a |- ps $.
$}

$(
=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
  Theorems
=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=-=
$)

${
  a1i.1 $e |- ph $.
  $( Inference form of ~ ax-1 .  (Contributed by TO, 5-May-2005.)
     (Proof shortened by Second Person, 6-Jun-2016.)
     (New usage is discouraged.) $)
  a1i $p |- ( ps -> ph ) $=
    wph wps wph wi a1i.1 wph wps ax-1 mp $.
$}

${
  a1ii.1 $e |- ph $.
  $( A compressed-proof example of ~ a1i .  (Contributed by TO,
     7-Jul-2007.)  (Proof modification is discouraged.) $)
  a1ii $p |- ( ps -> ph ) $=
    ( a1i ) ABCD $.
$}

$( An incomplete proof.  (Contributed by Tester One, 8-Aug-2008.) $)
unfinished $p |- ( ph -> ph ) $= ? $.
