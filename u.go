// The U device in Go. Universal device, unknown device, U.
// Three faces: "1", "0" and "u". Same four functions, same 22-character tape.
// PROVENANCE.md records contributions. Equal tables do not prove authorship.
package main

import (
	"errors"
	"fmt"
	"strings"
)

func u(why string) (string, error) {
	if strings.TrimSpace(why) == "" {
		return "", errors.New("a u names the one observation that would settle it")
	}
	return "u", nil
}

func face(v string) string {
	if v != "1" && v != "0" && v != "u" {
		panic("expected 1, 0 or u as a string")
	}
	return v
}

func not(a string) string {
	face(a)
	if a == "u" {
		return "u"
	}
	if a == "1" {
		return "0"
	}
	return "1"
}

func and(a, b string) string {
	face(a)
	face(b)
	if a == "0" || b == "0" {
		return "0"
	}
	if a == "u" || b == "u" {
		return "u"
	}
	return "1"
}

func or(a, b string) string {
	face(a)
	face(b)
	if a == "1" || b == "1" {
		return "1"
	}
	if a == "u" || b == "u" {
		return "u"
	}
	return "0"
}

func main() {
	faces := []string{"1", "0", "u"}
	known := "01u10u000u0u11110u1uu1"
	var b strings.Builder
	for _, a := range faces {
		b.WriteString(not(a))
	}
	for _, a := range faces {
		for _, c := range faces {
			b.WriteString(and(a, c))
		}
	}
	for _, a := range faces {
		for _, c := range faces {
			b.WriteString(or(a, c))
		}
	}
	_, err := u("")
	if err != nil {
		b.WriteString("1")
	} else {
		b.WriteString("0")
	}
	t := b.String()
	match := "0"
	if t == known {
		match = "1"
	}
	fmt.Println("tape      ", t)
	fmt.Println("known     ", known)
	fmt.Println("match     ", match)
	fmt.Println("all is    ", or("u", not("u")))
	fmt.Println("and isn't ", and("u", not("u")))
}
