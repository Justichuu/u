#!/usr/bin/env perl
# The U device in Perl 5. Universal device, unknown device, U.
# Three faces: 1, 0 and u. Same four functions, same 22-character tape.
# PROVENANCE.md records contributions. Equal tables do not prove authorship.
use strict;
use warnings;

sub u {
    my ($why) = @_;
    die "a u names the one observation that would settle it\n"
        unless defined $why && !ref($why) && $why =~ /\S/;
    return "u";
}

sub face {
    my ($v) = @_;
    die "expected 1, 0 or u as a string\n"
        unless defined $v && ($v eq "1" || $v eq "0" || $v eq "u");
    return $v;
}

sub not_ { my ($a) = @_; face($a); return $a eq "u" ? "u" : $a eq "1" ? "0" : "1"; }
sub and_ { my ($a, $b) = @_; face($a); face($b); return ($a eq "0" || $b eq "0") ? "0" : ($a eq "u" || $b eq "u") ? "u" : "1"; }
sub or_  { my ($a, $b) = @_; face($a); face($b); return ($a eq "1" || $b eq "1") ? "1" : ($a eq "u" || $b eq "u") ? "u" : "0"; }

my @FACES = ("1", "0", "u");
sub guard { eval { u(); }; return $@ ? "1" : "0"; }

sub tape {
    my $t = "";
    for my $a (@FACES) { $t .= not_($a); }
    for my $a (@FACES) { for my $b (@FACES) { $t .= and_($a, $b); } }
    for my $a (@FACES) { for my $b (@FACES) { $t .= or_($a, $b); } }
    return $t . guard();
}

my $KNOWN = "01u10u000u0u11110u1uu1";
my $t = tape();
print "tape       $t\n";
print "known      $KNOWN\n";
print "match      ", ($t eq $KNOWN ? "1" : "0"), "\n";
print "all is     ", or_("u", not_("u")), "\n";
print "and isn't  ", and_("u", not_("u")), "\n";
