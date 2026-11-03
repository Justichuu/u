#!/usr/bin/env ruby
# The U device in Ruby. Universal device, unknown device, U.
# Three faces: "1", "0" and "u". Same four functions, same 22-character tape.
# PROVENANCE.md records contributions. Equal tables do not prove authorship.

def u(why = nil)
  raise ArgumentError, "a u names the one observation that would settle it" if !why.is_a?(String) || why.strip.empty?
  "u"
end

def face(v)
  raise ArgumentError, "expected 1, 0 or u as a string" unless ["1", "0", "u"].include?(v)
  v
end

def not_(a)
  face(a)
  a == "u" ? "u" : (a == "1" ? "0" : "1")
end

def and_(a, b)
  face(a); face(b)
  (a == "0" || b == "0") ? "0" : ((a == "u" || b == "u") ? "u" : "1")
end

def or_(a, b)
  face(a); face(b)
  (a == "1" || b == "1") ? "1" : ((a == "u" || b == "u") ? "u" : "0")
end

FACES = ["1", "0", "u"].freeze
KNOWN = "01u10u000u0u11110u1uu1"

guard = begin
  u()
  "0"
rescue ArgumentError
  "1"
end

t = FACES.map { |a| not_(a) }.join +
    FACES.flat_map { |a| FACES.map { |b| and_(a, b) } }.join +
    FACES.flat_map { |a| FACES.map { |b| or_(a, b) } }.join +
    guard

puts "tape       #{t}"
puts "known      #{KNOWN}"
puts "match      #{t == KNOWN ? '1' : '0'}"
puts "all is     #{or_('u', not_('u'))}"
puts "and isn't  #{and_('u', not_('u'))}"
