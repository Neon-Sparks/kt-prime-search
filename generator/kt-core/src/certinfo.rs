//! The lines of a certificate after its proof (from 1.1.0): the number written out with its values, and the
//! settings of the hunt that found it.
//!
//! ```text
//! format = kt-base-cert-1
//! kind = cyclo-plus
//! b = 6
//! n = 3
//! member = b^(2^n)-b^(2^(n-1))+1 prime by N-1 (Pocklington), F = b^(2^(n-1)), a = 2:3 3:2
//! digits = 7
//! found = 2026-12-13T12:00:00Z
//! seconds = 0.01
//! program = kt 1.1.0
//!
//! number = 6^8-6^4+1
//!
//! hunt = my-tag
//! hunt kind = cyclo-plus
//! hunt seed = 7
//! ...
//! ```
//!
//! **The order.** First the proof, as every certificate has had it; then one `number` line per member, in the
//! kind's order; then the `hunt` lines and `note` lines. A line of the proof after one of these is an error.
//!
//! **What is checked.** A `number` line is part of what a checker checks: every checker works the number out again
//! from the certificate's values and refuses a certificate whose `number` lines differ from it ([`check_numbers`]).
//! A certificate without `number` lines (written before 1.1.0) is read as before. The `hunt` and `note` lines are
//! information: they say how the hunt was set up, nothing in the proof rests on them, and a checker reads them
//! without checking them (it cannot: they describe a run, not the number).
//!
//! **Who writes what.** Each certificate's `to_text` writes its proof and its `number` lines. A hunt then adds its
//! `hunt` lines to the file with [`add_hunt`], from its record ([`hunt_lines`]); `kt prove` adds [`no_hunt`].

use std::path::Path;

use crate::search::HuntRecord;

type Result<T> = std::result::Result<T, String>;

/// The key of a line with a number written out.
pub const NUMBER: &str = "number";
/// The key of a line of free words.
pub const NOTE: &str = "note";
/// The key of the hunt's first line (its tag), and with a space after it the start of every other line of the hunt.
pub const HUNT: &str = "hunt";

/// What `seconds` counts, said in every certificate a hunt writes.
pub const SECONDS_NOTE: &str = "\"seconds\" above is the time of this number's own test and proof; \"hunt seconds to this find\" is the hunt from its start, sieve and tests, over all its sessions";

/// The lines after the proof, as read.
#[derive(Clone, Debug, Default, PartialEq)]
pub struct Info {
    /// The `number` lines, in the file's order.
    pub numbers: Vec<String>,
    /// The `hunt` lines as (key, value), in the file's order; the first key is "hunt".
    pub hunt: Vec<(String, String)>,
    /// The `note` lines.
    pub notes: Vec<String>,
}

/// Whether `key` is one of the keys of the lines after the proof.
fn is_info_key(key: &str) -> bool {
    key == NUMBER || key == NOTE || key == HUNT || key.starts_with("hunt ")
}

/// Splits a certificate's text into its proof (the lines every format has had, joined by newlines, for the format's
/// own strict parser) and the lines after it. Blank lines are dropped. Errors: a line of the proof after a line of
/// the information, a repeated `hunt` key. A key with no value has no " = " once trimmed, so it stays with the proof
/// and the format's parser refuses it as a bad line.
pub fn split(text: &str) -> Result<(String, Info)> {
    let mut proof = String::new();
    let mut info = Info::default();
    let mut in_info = false;
    for line in text.lines().map(str::trim).filter(|l| !l.is_empty()) {
        let parts = line.split_once(" = ");
        match parts {
            Some((key, val)) if is_info_key(key) => {
                in_info = true;
                if key == NUMBER {
                    info.numbers.push(val.to_string());
                } else if key == NOTE {
                    info.notes.push(val.to_string());
                } else {
                    if info.hunt.iter().any(|(k, _)| k == key) {
                        return Err(format!("repeated key: {key}"));
                    }
                    info.hunt.push((key.to_string(), val.to_string()));
                }
            }
            _ => {
                if in_info {
                    return Err(format!("a line of the proof after the number or the hunt's settings: {line}"));
                }
                proof.push_str(line);
                proof.push('\n');
            }
        }
    }
    Ok((proof, info))
}

/// The `number` lines of a certificate, after a blank line: what `to_text` adds to the proof.
pub fn number_block(numbers: &[String]) -> String {
    if numbers.is_empty() {
        return String::new();
    }
    let mut s = String::from("\n");
    for n in numbers {
        s.push_str(&format!("{NUMBER} = {n}\n"));
    }
    s
}

/// Ok when the certificate has no `number` lines (written before 1.1.0) or exactly the expected ones, in order.
pub fn check_numbers(info: &Info, expected: &[String]) -> Result<()> {
    if info.numbers.is_empty() || info.numbers == expected {
        return Ok(());
    }
    Err(format!(
        "the number written out ({}) is not the number of the certificate's values ({})",
        info.numbers.join(", "),
        expected.join(", ")
    ))
}

/// The hunt's lines for a certificate made by a command and not by a hunt: "kt prove".
pub fn no_hunt(by: &str) -> Vec<(String, String)> {
    vec![(HUNT.to_string(), format!("none (made by {by} from the values given, not by a hunt)"))]
}

/// What the hunt's range runs over and the other values of its window, by the kind's family: (the range's letter,
/// the further lines).
fn window_lines(rec: &HuntRecord) -> (&'static str, Vec<(String, String)>) {
    let s = &rec.settings;
    let kind = rec.kind_name();
    let mut more = Vec::new();
    let mut push = |key: &str, val: Option<String>| {
        if let Some(v) = val {
            more.push((format!("{HUNT} {key}"), v));
        }
    };
    if crate::kind::base::base_by_name(kind).is_some() {
        push("n", s.n.map(|n| n.to_string()));
        return ("b", more);
    }
    if let Some(k) = crate::kind::sparse::sparse_by_name(kind) {
        if k.per_prime() {
            return ("p", more);
        }
        push("m", s.n.map(|n| n.to_string()));
        return ("k", more);
    }
    if let Some(k) = crate::kind::spiral::spiral_by_name(kind) {
        push("L", s.n.map(|n| n.to_string()));
        push("b", s.k.clone());
        if k.has_j() {
            push("j", s.e.map(|e| e.to_string()));
        }
        return ("a", more);
    }
    if s.mode == "family" {
        push("k", s.k.as_ref().map(|k| rec.k_label.as_ref().map_or(k.clone(), |l| format!("{k} ({l})"))));
        push("e", s.e.map(|e| e.to_string()));
        return ("c", more);
    }
    push("bits of K", s.k_bits.map(|b| b.to_string()));
    push("m", s.m.map(|m| m.to_string()));
    ("K", more)
}

/// The settings of the hunt behind a find, for its certificate: the tag, the kind, the size asked for, the seed, the
/// range, the sieve depth, the arithmetic and the order of the tests, the device and batch of the session that made
/// the find, the threads, and how far the hunt had come (`seconds`: from its start, over all sessions). The record
/// is the one the find has just been applied to.
pub fn hunt_lines(rec: &HuntRecord, device: &str, batch: usize, seconds: f64) -> Vec<(String, String)> {
    let s = &rec.settings;
    let (letter, more) = window_lines(rec);
    let range = |lo: u64, hi: u64| format!("{letter} from {lo} up to (not including) {hi}");
    let mut out = vec![
        (HUNT.to_string(), rec.tag.clone()),
        (format!("{HUNT} kind"), rec.kind_name().to_string()),
        (format!("{HUNT} mode"), s.mode.clone()),
        (format!("{HUNT} digits"), if s.exact_digits { format!("{} (exactly)", s.digits) } else { s.digits.to_string() }),
        (format!("{HUNT} seed"), s.seed.to_string()),
    ];
    out.extend(more);
    out.push((format!("{HUNT} range"), range(s.range_lo, s.range_hi)));
    if let Some(w) = rec.windows.last() {
        out.push((format!("{HUNT} window"), format!("{}: {}", w.window + 1, range(w.range_lo, w.range_hi))));
    }
    out.push((format!("{HUNT} sieve depth"), format!("{} (asked: {})", rec.window_depth(), s.depth)));
    out.push((format!("{HUNT} arithmetic"), format!("{} (asked: {})", s.reduce_resolved, s.reduce)));
    out.push((format!("{HUNT} test order"), s.chain.clone()));
    out.push((format!("{HUNT} device"), format!("{}, batch {batch}", if device == "cpu" { "processor" } else { device })));
    out.push((format!("{HUNT} threads"), rec.threads.to_string()));
    out.push((format!("{HUNT} tests to this find"), rec.first_tests().to_string()));
    out.push((format!("{HUNT} seconds to this find"), format!("{seconds:.1}")));
    out
}

/// Adds the hunt's lines (and, after a hunt, the note on `seconds`) to the certificate at `path`: the text as it is,
/// less any `hunt` and `note` lines it had, then a blank line and the new lines. The result must still split.
pub fn add_hunt(path: &Path, lines: &[(String, String)]) -> Result<()> {
    let text = std::fs::read_to_string(path).map_err(|e| format!("{}: {e}", path.display()))?;
    let mut out = String::new();
    for line in text.lines() {
        let key = line.trim().split_once(" = ").map(|(k, _)| k);
        if key.is_some_and(|k| k == NOTE || k == HUNT || k.starts_with("hunt ")) {
            continue;
        }
        out.push_str(line);
        out.push('\n');
    }
    let mut out = out.trim_end().to_string();
    out.push_str("\n\n");
    for (k, v) in lines {
        out.push_str(&format!("{k} = {v}\n"));
    }
    if lines.len() > 1 {
        out.push_str(&format!("{NOTE} = {SECONDS_NOTE}\n"));
    }
    split(&out)?;
    crate::search::write_atomic(path, out.as_bytes())
}

/// For the hunts' tests: the certificate of a find of `rec` has its number written out and, after it, the hunt's
/// lines from the record (tag, kind, seed, range, depth, device, threads), how far the hunt had come at the find
/// (at least one test and at most the record's), and the note on `seconds`.
#[cfg(test)]
pub(crate) fn assert_hunt_lines(text: &str, rec: &HuntRecord) {
    let (_, info) = split(text).unwrap_or_else(|e| panic!("{e}:\n{text}"));
    assert!(!info.numbers.is_empty(), "no number line:\n{text}");
    let get = |key: &str| info.hunt.iter().find(|(k, _)| k == key).map(|(_, v)| v.as_str()).unwrap_or_else(|| panic!("no line {key}:\n{text}"));
    assert_eq!(info.hunt[0], (HUNT.to_string(), rec.tag.clone()), "{text}");
    assert_eq!(get("hunt kind"), rec.kind_name());
    assert_eq!(get("hunt mode"), rec.settings.mode);
    assert_eq!(get("hunt seed"), rec.settings.seed.to_string());
    assert!(get("hunt digits").starts_with(&rec.settings.digits.to_string()), "{text}");
    assert!(get("hunt range").contains(&format!("from {} up to (not including) {}", rec.settings.range_lo, rec.settings.range_hi)), "{text}");
    assert!(get("hunt sieve depth").ends_with(&format!("(asked: {})", rec.settings.depth)), "{text}");
    assert_eq!(get("hunt test order"), rec.settings.chain);
    assert!(get("hunt device").contains(", batch "), "{text}");
    assert_eq!(get("hunt threads"), rec.threads.to_string());
    let tests: u64 = get("hunt tests to this find").parse().unwrap();
    assert!(tests >= 1 && tests <= rec.first_tests(), "{tests} of {}:\n{text}", rec.first_tests());
    let secs: f64 = get("hunt seconds to this find").parse().unwrap();
    assert!(secs >= 0.0 && secs <= rec.total_seconds + 0.1, "{secs} of {}:\n{text}", rec.total_seconds);
    assert_eq!(info.notes, [SECONDS_NOTE], "{text}");
    // After the proof's last line: a blank line, the numbers, a blank line, the hunt.
    let at = |needle: &str| text.find(needle).unwrap_or_else(|| panic!("no {needle:?}:\n{text}"));
    assert!(at("\nprogram = ") < at("\n\nnumber = ") && at("\n\nnumber = ") < at("\n\nhunt = "), "{text}");
}

#[cfg(test)]
mod tests {
    use super::*;

    const OLD: &str = "format = kt-base-cert-1\nkind = cyclo-plus\nb = 6\nn = 3\nmember = x\ndigits = 7\nfound = t\nseconds = 0.01\nprogram = kt 1.0.0\n";

    #[test]
    fn split_leaves_an_old_certificate_whole() {
        let (proof, info) = split(OLD).unwrap();
        assert_eq!(proof, OLD);
        assert_eq!(info, Info::default());
    }

    #[test]
    fn split_takes_the_number_the_hunt_and_the_notes() {
        let text = format!("{OLD}\nnumber = 6^8-6^4+1\n\nhunt = tag\nhunt seed = 7\nnote = words = more\n");
        let (proof, info) = split(&text).unwrap();
        assert_eq!(proof, OLD);
        assert_eq!(info.numbers, ["6^8-6^4+1"]);
        assert_eq!(info.hunt, [("hunt".to_string(), "tag".to_string()), ("hunt seed".to_string(), "7".to_string())]);
        assert_eq!(info.notes, ["words = more"]);
    }

    #[test]
    fn split_refuses_a_proof_line_after_the_information() {
        let text = format!("{OLD}\nnumber = 6^8-6^4+1\nb = 7\n");
        assert!(split(&text).unwrap_err().contains("after the number"), "{:?}", split(&text));
    }

    #[test]
    fn split_refuses_a_repeated_hunt_key_and_leaves_a_key_without_value_to_the_parser() {
        assert!(split(&format!("{OLD}hunt seed = 1\nhunt seed = 2\n")).unwrap_err().contains("repeated key: hunt seed"));
        let (proof, info) = split(&format!("{OLD}number =  \n")).unwrap();
        assert!(proof.ends_with("number =\n") && info.numbers.is_empty(), "{proof}");
    }

    #[test]
    fn a_key_that_only_begins_like_hunt_stays_with_the_proof() {
        // "hunter" is no key of the information: the format's own parser then refuses it as unknown.
        let (proof, info) = split(&format!("{OLD}hunter = 1\n")).unwrap();
        assert!(proof.ends_with("hunter = 1\n"));
        assert!(info.hunt.is_empty());
    }

    #[test]
    fn check_numbers_takes_none_or_the_expected_ones_only() {
        let want = ["3*2^5-1".to_string(), "3*2^5+1".to_string()];
        let with = |n: &[&str]| Info { numbers: n.iter().map(|s| s.to_string()).collect(), ..Info::default() };
        assert!(check_numbers(&with(&[]), &want).is_ok());
        assert!(check_numbers(&with(&["3*2^5-1", "3*2^5+1"]), &want).is_ok());
        for bad in [&["3*2^5-1"][..], &["3*2^5+1", "3*2^5-1"], &["3*2^6-1", "3*2^5+1"], &["3*2^5-1", "3*2^5+1", "3*2^5+1"]] {
            let e = check_numbers(&with(bad), &want).unwrap_err();
            assert!(e.contains("is not the number of the certificate's values"), "{e}");
        }
    }

    #[test]
    fn number_block_is_a_blank_line_and_one_line_each() {
        assert_eq!(number_block(&["a".into(), "b".into()]), "\nnumber = a\nnumber = b\n");
    }

    fn record(json: &str) -> HuntRecord {
        serde_json::from_str(json).unwrap()
    }

    /// A record of each family with the fields `hunt_lines` reads; the rest as a new tag has them.
    fn rec_json(settings: &str, extra: &str) -> String {
        format!(
            r#"{{"format":"kt-hunt-2","tag":"t1","settings":{settings},"k_label":null,"depth_rule":"","threads":12,
            "twins_target":1,"pair_digits":[1,1],"candidates":10,"sieve_file":"","sieve_stages":[],"depth":65536,
            "sieve_seconds":0.0,"t_test":0.0,"t_test_samples":[],"survivors":5,"expected_tests_per_twin":1.0,
            "next_index":41,"tests_minus":0,"tests_plus":41,"minus_primes":0,"twins":[],"rejected":[],
            "test_seconds":0.0,"total_seconds":0.0,"status":"running","sessions":[]{extra}}}"#
        )
    }

    fn get<'a>(lines: &'a [(String, String)], key: &str) -> Option<&'a str> {
        lines.iter().find(|(k, _)| k == key).map(|(_, v)| v.as_str())
    }

    #[test]
    fn hunt_lines_of_a_base_hunt_name_the_seed_the_range_and_the_device() {
        let rec = record(&rec_json(
            r#"{"mode":"record","k":null,"k_bits":null,"digits":30000,"m":null,"e":null,"range_lo":21085049,
            "range_hi":21096906,"seed":62378,"depth":"auto","reduce":"auto","reduce_resolved":"card",
            "exact_digits":false,"chain":"checked","kind":"cyclo-plus","n":12}"#,
            "",
        ));
        let l = hunt_lines(&rec, "Some Card", 64, 760.04);
        assert_eq!(l[0], ("hunt".to_string(), "t1".to_string()));
        assert_eq!(get(&l, "hunt kind"), Some("cyclo-plus"));
        assert_eq!(get(&l, "hunt mode"), Some("record"));
        assert_eq!(get(&l, "hunt digits"), Some("30000"));
        assert_eq!(get(&l, "hunt seed"), Some("62378"));
        assert_eq!(get(&l, "hunt n"), Some("12"));
        assert_eq!(get(&l, "hunt range"), Some("b from 21085049 up to (not including) 21096906"));
        assert_eq!(get(&l, "hunt window"), None);
        assert_eq!(get(&l, "hunt sieve depth"), Some("65536 (asked: auto)"));
        assert_eq!(get(&l, "hunt arithmetic"), Some("card (asked: auto)"));
        assert_eq!(get(&l, "hunt test order"), Some("checked"));
        assert_eq!(get(&l, "hunt device"), Some("Some Card, batch 64"));
        assert_eq!(get(&l, "hunt threads"), Some("12"));
        assert_eq!(get(&l, "hunt tests to this find"), Some("41"));
        assert_eq!(get(&l, "hunt seconds to this find"), Some("760.0"));
    }

    #[test]
    fn hunt_lines_of_a_twin_hunt_count_the_minus_tests_and_name_k_and_m() {
        let rec = record(
            &rec_json(
                r#"{"mode":"record","k":null,"k_bits":40,"digits":300,"m":954,"e":null,"range_lo":11,"range_hi":99,
                "seed":1,"depth":"1048576","reduce":"vfft","reduce_resolved":"vfft","exact_digits":true,"chain":"plain"}"#,
                "",
            )
            .replace(r#""tests_minus":0"#, r#""tests_minus":27"#),
        );
        let l = hunt_lines(&rec, "cpu", 16, 1.26);
        assert_eq!(get(&l, "hunt kind"), Some("twin"));
        assert_eq!(get(&l, "hunt digits"), Some("300 (exactly)"));
        assert_eq!(get(&l, "hunt bits of K"), Some("40"));
        assert_eq!(get(&l, "hunt m"), Some("954"));
        assert_eq!(get(&l, "hunt range"), Some("K from 11 up to (not including) 99"));
        assert_eq!(get(&l, "hunt device"), Some("processor, batch 16"));
        assert_eq!(get(&l, "hunt tests to this find"), Some("27"));
    }

    #[test]
    fn hunt_lines_of_a_family_hunt_name_k_e_and_the_range_of_c() {
        let rec = record(
            &rec_json(
                r#"{"mode":"family","k":"105","k_bits":null,"digits":300,"m":null,"e":7,"range_lo":3,"range_hi":9,
                "seed":0,"depth":"auto","reduce":"special","reduce_resolved":"special","exact_digits":false,"chain":"plain"}"#,
                "",
            )
            .replace(r#""k_label":null"#, r#""k_label":"table:3""#),
        );
        let l = hunt_lines(&rec, "cpu", 8, 2.0);
        assert_eq!(get(&l, "hunt mode"), Some("family"));
        assert_eq!(get(&l, "hunt k"), Some("105 (table:3)"));
        assert_eq!(get(&l, "hunt e"), Some("7"));
        assert_eq!(get(&l, "hunt range"), Some("c from 3 up to (not including) 9"));
    }

    #[test]
    fn hunt_lines_of_the_sparse_and_spiral_kinds_use_their_own_letters() {
        let set = |kind: &str, k: &str, e: &str, n: &str| {
            format!(
                r#"{{"mode":"record","k":{k},"k_bits":null,"digits":5000,"m":null,"e":{e},"range_lo":5,"range_hi":50,
                "seed":3,"depth":"auto","reduce":"generic","reduce_resolved":"generic","exact_digits":false,
                "chain":"gmp","kind":"{kind}","n":{n}}}"#
            )
        };
        let roof = hunt_lines(&record(&rec_json(&set("roof", "null", "null", "16608"), "")), "cpu", 4, 1.0);
        assert_eq!(get(&roof, "hunt m"), Some("16608"));
        assert_eq!(get(&roof, "hunt range"), Some("k from 5 up to (not including) 50"));
        let gm = hunt_lines(&record(&rec_json(&set("gm-norm", "null", "null", "0"), "")), "cpu", 4, 1.0);
        assert_eq!(get(&gm, "hunt range"), Some("p from 5 up to (not including) 50"));
        assert_eq!(get(&gm, "hunt m"), None);
        let mult = hunt_lines(&record(&rec_json(&set("gmult", "\"76128\"", "1", "512"), "")), "cpu", 4, 1.0);
        assert_eq!(get(&mult, "hunt L"), Some("512"));
        assert_eq!(get(&mult, "hunt b"), Some("76128"));
        assert_eq!(get(&mult, "hunt j"), Some("1"));
        assert_eq!(get(&mult, "hunt range"), Some("a from 5 up to (not including) 50"));
        let spiral = hunt_lines(&record(&rec_json(&set("gspiral", "\"76180\"", "null", "512"), "")), "cpu", 4, 1.0);
        assert_eq!(get(&spiral, "hunt j"), None);
    }

    #[test]
    fn hunt_lines_in_a_later_window_give_that_window_and_its_depth() {
        let rec = record(&rec_json(
            r#"{"mode":"record","k":null,"k_bits":40,"digits":300,"m":954,"e":null,"range_lo":11,"range_hi":99,
            "seed":1,"depth":"auto","reduce":"vfft","reduce_resolved":"vfft","exact_digits":false,"chain":"checked",
            "kind":"proth"}"#,
            r#","windows":[{"window":1,"range_lo":99,"range_hi":187,"candidates":44,"first_index":30,"sieve_file":"",
            "sieve_stages":[],"depth":131072,"sieve_seconds":0.0,"survivors":4}]"#,
        ));
        let l = hunt_lines(&rec, "cpu", 4, 1.0);
        assert_eq!(get(&l, "hunt range"), Some("K from 11 up to (not including) 99"));
        assert_eq!(get(&l, "hunt window"), Some("2: K from 99 up to (not including) 187"));
        assert_eq!(get(&l, "hunt sieve depth"), Some("131072 (asked: auto)"));
    }

    #[test]
    fn add_hunt_appends_after_the_number_and_replaces_what_was_there() {
        let dir = std::env::temp_dir().join(format!("kt_certinfo_{}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        let path = dir.join("a.cert");
        let before = format!("{OLD}\nnumber = 6^8-6^4+1\n");
        std::fs::write(&path, &before).unwrap();
        add_hunt(&path, &[("hunt".into(), "t1".into()), ("hunt seed".into(), "7".into())]).unwrap();
        let text = std::fs::read_to_string(&path).unwrap();
        assert_eq!(text, format!("{before}\nhunt = t1\nhunt seed = 7\nnote = {SECONDS_NOTE}\n"));
        // A second call replaces the hunt's lines and the note; a certificate made without a hunt has no note.
        add_hunt(&path, &no_hunt("kt prove")).unwrap();
        let text = std::fs::read_to_string(&path).unwrap();
        assert_eq!(text, format!("{before}\nhunt = none (made by kt prove from the values given, not by a hunt)\n"));
        let (proof, info) = split(&text).unwrap();
        assert_eq!((proof.as_str(), info.numbers.len(), info.hunt.len(), info.notes.len()), (OLD, 1, 1, 0));
        std::fs::remove_dir_all(&dir).unwrap();
    }
}
