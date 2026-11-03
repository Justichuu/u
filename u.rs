// The U device in Rust. Universal device, unknown device, U.
// Three faces: '1', '0' and 'u'. Same four functions, same 22-character tape.
// PROVENANCE.md records contributions. Equal tables do not prove authorship.

fn u(why: &str) -> Result<char, &'static str> {
    if why.trim().is_empty() {
        Err("a u names the one observation that would settle it")
    } else {
        Ok('u')
    }
}

fn face(v: char) -> char {
    match v {
        '1' | '0' | 'u' => v,
        _ => panic!("expected 1, 0 or u"),
    }
}

fn not(a: char) -> char {
    match face(a) {
        'u' => 'u',
        '1' => '0',
        _ => '1',
    }
}

fn and(a: char, b: char) -> char {
    face(a);
    face(b);
    if a == '0' || b == '0' {
        '0'
    } else if a == 'u' || b == 'u' {
        'u'
    } else {
        '1'
    }
}

fn or(a: char, b: char) -> char {
    face(a);
    face(b);
    if a == '1' || b == '1' {
        '1'
    } else if a == 'u' || b == 'u' {
        'u'
    } else {
        '0'
    }
}

fn main() {
    let faces = ['1', '0', 'u'];
    let known = "01u10u000u0u11110u1uu1";
    let mut t = String::with_capacity(22);
    for &a in &faces {
        t.push(not(a));
    }
    for &a in &faces {
        for &b in &faces {
            t.push(and(a, b));
        }
    }
    for &a in &faces {
        for &b in &faces {
            t.push(or(a, b));
        }
    }
    t.push(if u("").is_err() && u("   ").is_err() && u("measure") == Ok('u') { '1' } else { '0' });
    println!("tape       {}", t);
    println!("known      {}", known);
    println!("match      {}", if t == known { "1" } else { "0" });
    println!("all is     {}", or('u', not('u')));
    println!("and isn't  {}", and('u', not('u')));
}
