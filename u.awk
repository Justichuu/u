#!/usr/bin/awk -f
# The U device in POSIX AWK (gawk, mawk, nawk).
# Three faces: 1, 0 and u. Same four functions, same 22-character tape.
# PROVENANCE.md records contributions. Equal tables do not prove authorship.

function u(why) {
    if (why !~ /[^ \t\r\n]/) return "REFUSED"
    return "u"
}
function face(v) {
    if (v != "1" && v != "0" && v != "u") exit 1
    return v
}
function not_(a) { face(a); return a == "u" ? "u" : a == "1" ? "0" : "1" }
function and_(a, b) { face(a); face(b); return (a == "0" || b == "0") ? "0" : (a == "u" || b == "u") ? "u" : "1" }
function or_(a, b)  { face(a); face(b); return (a == "1" || b == "1") ? "1" : (a == "u" || b == "u") ? "u" : "0" }
function guard()    { return u("") == "REFUSED" ? "1" : "0" }

BEGIN {
    split("1 0 u", F, " ")
    t = ""
    for (i = 1; i <= 3; i++) t = t not_(F[i])
    for (i = 1; i <= 3; i++) for (j = 1; j <= 3; j++) t = t and_(F[i], F[j])
    for (i = 1; i <= 3; i++) for (j = 1; j <= 3; j++) t = t or_(F[i], F[j])
    t = t guard()
    known = "01u10u000u0u11110u1uu1"
    print "tape       " t
    print "known      " known
    print "match      " (t == known ? "1" : "0")
    print "all is     " or_("u", not_("u"))
    print "and isn't  " and_("u", not_("u"))
    exit 0
}
