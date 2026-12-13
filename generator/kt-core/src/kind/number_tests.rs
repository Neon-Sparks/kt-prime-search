//! From 1.1.0 every certificate writes its number out after the proof, one `number` line per member, and may carry
//! the lines of the hunt after those ([`crate::certinfo`]). For each of the five formats: the text ends with the
//! expected `number` lines; it reads back; the same text without them (a certificate written before 1.1.0) reads
//! back to the same certificate; a changed `number` line is refused with words that say so; the hunt's lines after
//! the number are read; a line of the proof after the number is refused. The separate checker
//! (`software/recheck_cert.py`) writes every number out with its own code and refuses the same changes.

use super::base::{CYCLO, GFERMAT};
use super::base_proof::{BaseCertificate, MemberProof};
use super::cm_proof::CmCertificate;
use super::sparse::{EM_NORM, GM_NORM, ROOF};
use super::sparse_proof::SparseCertificate;
use super::spiral::SpiralParams;
use super::*;
use crate::proof::Certificate;

/// Whether the format's own parser reads the text, by its format line.
fn parse(text: &str) -> Result<()> {
    let format = text.lines().find_map(|l| l.strip_prefix("format = ")).unwrap_or("");
    match format {
        "kt-cert-1" => Certificate::from_text(text).map(|_| ()),
        "kt-cert-2" => KindCertificate::from_text(text).map(|_| ()),
        "kt-base-cert-1" => BaseCertificate::from_text(text).map(|_| ()),
        "kt-sparse-cert-1" => SparseCertificate::from_text(text).map(|_| ()),
        "kt-cm-cert-1" => CmCertificate::from_text(text).map(|_| ()),
        other => Err(format!("no parser for {other}")),
    }
}

fn spiral(kind: &str, p: SpiralParams) -> String {
    CmCertificate {
        kind: kind.to_string(),
        params: p,
        a_coef: Integer::from(1),
        b_coef: Integer::from(2),
        x: Integer::from(3),
        y: Integer::from(4),
        factors: vec![(Integer::from(5), 1)],
        digits: 9,
        found_utc: "2026-12-13T12:00:00Z".into(),
        seconds: 0.5,
        program: "kt test".into(),
    }
    .to_text()
}

/// A certificate's text of every format and shape of number, with the numbers it must write out. The proofs are
/// not true ones: these tests are about the text.
fn cases() -> Vec<(String, Vec<&'static str>)> {
    let f = Form { k: Integer::from(3), m: 5 };
    let kind2 = |name: &str, tags: &[u32]| KindCertificate::new(name, by_name(name).unwrap().members(), &f, tags, 0.5).to_text();
    let pock = || MemberProof::Pocklington(vec![(2, 3), (3, 2)]);
    vec![
        (Certificate::new(&f, 5, 3, 0.5).to_text(), vec!["3*2^5-1", "3*2^5+1"]),
        (kind2("riesel", &[3]), vec!["3*2^5-1"]),
        (kind2("proth", &[3]), vec!["3*2^5+1"]),
        (kind2("sophie", &[3, 3]), vec!["3*2^5-1", "3*2^6-1"]),
        (kind2("bitwin", &[3, 3, 3, 3]), vec!["3*2^5-1", "3*2^5+1", "3*2^6-1", "3*2^6+1"]),
        (BaseCertificate::new(&GFERMAT, 6, 3, &[pock()], 0.5).to_text(), vec!["6^8+1"]),
        (
            BaseCertificate::new(&CYCLO, 6, 3, &[pock(), MemberProof::Morrison { p: 1, q: 2 }], 0.5).to_text(),
            vec!["6^8-6^4+1", "6^8-6^4-1"],
        ),
        (SparseCertificate::new(&ROOF, 100, 9, 3, 0.5).to_text(), vec!["2^200-9*2^100+1"]),
        (SparseCertificate::new(&GM_NORM, 0, 113, 3, 0.5).to_text(), vec!["2^113-2^57+1"]),
        // em-norm has either sign, by p mod 12: minus at p = 13, plus at p = 79.
        (SparseCertificate::new(&EM_NORM, 0, 13, 2, 0.5).to_text(), vec!["3^13-3^7+1"]),
        (SparseCertificate::new(&EM_NORM, 0, 79, 2, 0.5).to_text(), vec!["3^79+3^40+1"]),
        (spiral("gspiral", SpiralParams { l: 8, a: 3, b: 5, j: 0 }), vec!["|(3+5i)^8-i|^2"]),
        (spiral("gspiral-mirror", SpiralParams { l: 8, a: 3, b: 5, j: 0 }), vec!["|(3+5i)^8+i|^2"]),
        (spiral("gmult", SpiralParams { l: 8, a: 3, b: -5, j: 3 }), vec!["|(1+i)^3*(3-5i)^8-i|^2"]),
        (spiral("espiral", SpiralParams { l: 6, a: 3, b: 5, j: 0 }), vec!["Norm((3+5w)^6+w)"]),
    ]
}

/// The text without its `number` lines and the blank line before them: as a certificate was written before 1.1.0.
fn before_1_1(text: &str) -> String {
    let lines: Vec<&str> = text.lines().filter(|l| !l.is_empty() && !l.starts_with("number = ")).collect();
    lines.join("\n") + "\n"
}

#[test]
fn every_format_writes_its_number_after_the_proof() {
    for (text, numbers) in cases() {
        let block: String = numbers.iter().map(|n| format!("number = {n}\n")).collect();
        let tail = format!("\n\n{block}");
        assert!(text.ends_with(&tail), "the text does not end with {tail:?}:\n{text}");
        // The line before the blank line is the proof's last one, as it was.
        let proof = &text[..text.len() - tail.len()];
        assert!(proof.lines().last().unwrap().starts_with("program = "), "{text}");
        assert_eq!(text.matches("number = ").count(), numbers.len(), "{text}");
        parse(&text).unwrap_or_else(|e| panic!("{e}:\n{text}"));
    }
}

#[test]
fn a_certificate_written_before_1_1_reads_as_before() {
    for (text, _) in cases() {
        let old = before_1_1(&text);
        assert!(!old.contains("number"), "{old}");
        parse(&old).unwrap_or_else(|e| panic!("{e}:\n{old}"));
    }
    // And to the same certificate, here for the two with public fields compared whole.
    let (text, _) = &cases()[0];
    assert_eq!(Certificate::from_text(&before_1_1(text)).unwrap(), Certificate::from_text(text).unwrap());
    let (text, _) = &cases()[6];
    assert_eq!(BaseCertificate::from_text(&before_1_1(text)).unwrap(), BaseCertificate::from_text(text).unwrap());
}

#[test]
fn a_changed_number_line_is_refused_with_words_that_say_so() {
    for (text, numbers) in cases() {
        let mut bad = Vec::new();
        // The first number changed; one number left out (where there are two or more); one added.
        bad.push(text.replacen("number = ", "number = 1", 1));
        if numbers.len() > 1 {
            let first = format!("number = {}\n", numbers[0]);
            bad.push(text.replacen(&first, "", 1));
        }
        bad.push(format!("{text}number = {}\n", numbers[0]));
        for b in bad {
            let e = parse(&b).expect_err(&b);
            assert!(e.contains("is not the number of the certificate's values"), "{e}:\n{b}");
        }
    }
}

#[test]
fn the_lines_of_a_hunt_after_the_number_are_read_and_a_proof_line_there_is_refused() {
    for (text, _) in cases() {
        let with_hunt = format!("{text}\nhunt = my-tag\nhunt seed = 62378\nhunt range = b from 2 up to (not including) 9\nnote = words\n");
        parse(&with_hunt).unwrap_or_else(|e| panic!("{e}:\n{with_hunt}"));
        // A repeated key of the hunt, and a line of the proof after the number.
        assert!(parse(&format!("{with_hunt}hunt seed = 1\n")).unwrap_err().contains("repeated key"), "{with_hunt}");
        let e = parse(&format!("{text}digits = 5\n")).unwrap_err();
        assert!(e.contains("after the number"), "{e}");
        // The hunt's lines on a certificate without number lines (none of today's programs writes one so).
        parse(&format!("{}hunt = my-tag\n", before_1_1(&text))).unwrap();
    }
}

/// The separate checker's lines for these texts, in order (one file each), in one arithmetic.
fn python_lines(texts: &[String], no_gmp: bool) -> Vec<String> {
    let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("..").join("..");
    let dir = std::env::temp_dir().join(format!("kt_number_{}_{no_gmp}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    std::fs::create_dir_all(&dir).unwrap();
    let files: Vec<_> = (0..texts.len()).map(|i| dir.join(format!("{i:03}.cert"))).collect();
    for (f, t) in files.iter().zip(texts) {
        std::fs::write(f, t).unwrap();
    }
    let o = std::process::Command::new("python")
        .arg("software/recheck_cert.py")
        .args(if no_gmp { &["--no-gmp"][..] } else { &[][..] })
        .args(&files)
        .current_dir(root)
        .output()
        .expect("python runs");
    let lines: Vec<String> = String::from_utf8_lossy(&o.stdout).lines().map(str::to_string).collect();
    assert_eq!(lines.len(), texts.len(), "one line per file: {}", String::from_utf8_lossy(&o.stderr));
    let _ = std::fs::remove_dir_all(&dir);
    lines
}

/// The separate checker writes each number out as the program does: it finds no fault with the `number` lines of
/// the program's text (most of these proofs are not true ones, so it then refuses the proof, for another reason), and it
/// refuses a changed, a missing and an added `number` line, a repeated key of the hunt and a line of the proof
/// after the number, in both its arithmetics.
#[test]
fn the_separate_checker_writes_the_same_numbers_and_refuses_changed_ones() {
    const WRONG: &str = "is not the number of the certificate's values";
    let mut texts = Vec::new();
    let mut want: Vec<(&str, bool)> = Vec::new(); // (the words, whether the line must have them)
    for (text, numbers) in cases() {
        texts.push(format!("{text}\nhunt = my-tag\nhunt seed = 62378\nnote = words\n"));
        want.push((WRONG, false));
        texts.push(text.replacen("number = ", "number = 1", 1));
        want.push((WRONG, true));
        if numbers.len() > 1 {
            texts.push(text.replacen(&format!("number = {}\n", numbers[0]), "", 1));
            want.push((WRONG, true));
        }
        texts.push(format!("{text}number = {}\n", numbers[0]));
        want.push((WRONG, true));
        texts.push(format!("{text}hunt seed = 1\nhunt seed = 2\n"));
        want.push(("repeated key 'hunt seed'", true));
        texts.push(format!("{text}digits = 5\n"));
        want.push(("after the number", true));
    }
    for no_gmp in [false, true] {
        let lines = python_lines(&texts, no_gmp);
        for ((line, (words, has)), text) in lines.iter().zip(&want).zip(&texts) {
            assert_eq!(line.contains(words), *has, "no_gmp = {no_gmp}: {line}\n{text}");
            // A changed text is refused. (An unchanged one is refused too, for its proof, unless the made-up
            // proof happens to be a true one: em-norm at p = 79 with a = 2 is.)
            if *has {
                assert!(line.starts_with("FAIL "), "{line}\n{text}");
            }
        }
    }
}
