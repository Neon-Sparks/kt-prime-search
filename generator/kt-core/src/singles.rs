//! The list of single primes a hunt for pairs, triples or chains meets on its way (1.1.0, the option
//! `--keep-singles`): a member found prime by the hunt's own test while the whole group is not a find.
//!
//! The list is a text file `<tag>.singles.txt` in the results folder: a header of comment lines (`#`), then one
//! line per prime with four fields separated by tabs: the number as text, its decimal digits, its form, and the
//! test that decided it. No certificate is written for these primes; `kt prove` proves any of them with one. A
//! number is written once: a hunt that tests a position again after a restart finds it in the list already.

use std::collections::HashSet;
use std::fs::OpenOptions;
use std::io::Write;
use std::path::{Path, PathBuf};

/// The list's file name for a hunt's tag.
pub fn file_name(tag: &str) -> String {
    format!("{tag}.singles.txt")
}

/// The open list of one hunt.
pub struct Singles {
    path: PathBuf,
    seen: HashSet<String>,
}

impl Singles {
    /// Opens the list of `tag` in `results`, reading what an earlier session wrote; a new list is made with its
    /// header, so that the file shows from the hunt's start that its single primes are kept (the window reads
    /// that when a hunt is continued).
    pub fn open(results: &Path, tag: &str) -> Result<Singles, String> {
        let path = results.join(file_name(tag));
        let fault = |e: std::io::Error| format!("{}: {e}", path.display());
        let seen = match std::fs::read_to_string(&path) {
            Ok(text) => text.lines().filter(|l| !l.starts_with('#') && !l.is_empty()).map(|l| l.split('\t').next().unwrap_or(l).to_string()).collect(),
            Err(e) if e.kind() == std::io::ErrorKind::NotFound => {
                std::fs::create_dir_all(results).and_then(|()| std::fs::write(&path, HEADER)).map_err(fault)?;
                HashSet::new()
            }
            Err(e) => return Err(fault(e)),
        };
        Ok(Singles { path, seen })
    }

    /// The numbers in the list.
    pub fn len(&self) -> usize {
        self.seen.len()
    }

    pub fn is_empty(&self) -> bool {
        self.seen.is_empty()
    }

    pub fn path(&self) -> &Path {
        &self.path
    }

    /// Writes one prime to the list unless it is there already; whether it was written.
    pub fn keep(&mut self, text: &str, digits: usize, form: &str, test: &str) -> Result<bool, String> {
        if self.seen.contains(text) {
            return Ok(false);
        }
        let fault = |e: std::io::Error| format!("{}: {e}", self.path.display());
        // The header again only where the file was taken away while the hunt ran.
        let head = if self.path.exists() { "" } else { HEADER };
        let mut f = OpenOptions::new().create(true).append(true).open(&self.path).map_err(fault)?;
        f.write_all(format!("{head}{text}\t{digits}\t{form}\t{test}\n").as_bytes()).and_then(|()| f.flush()).map_err(fault)?;
        self.seen.insert(text.to_string());
        Ok(true)
    }
}

/// The list's first lines.
const HEADER: &str = "# Single primes met by this hunt: members found prime by the hunt's own test where the whole group was not a find.\n\
# One per line: the number, its decimal digits, its form, the test that decided it (tabs between them).\n\
# These primes have no certificate. To prove one with a certificate: kt prove (see the user guide).\n";

#[cfg(test)]
mod tests {
    use super::*;

    fn temp(name: &str) -> PathBuf {
        let d = std::env::temp_dir().join(format!("kt_singles_{name}_{}", std::process::id()));
        let _ = std::fs::remove_dir_all(&d);
        std::fs::create_dir_all(&d).unwrap();
        d
    }

    #[test]
    fn a_prime_is_written_once_and_found_again_after_a_restart() {
        let dir = temp("once");
        let mut s = Singles::open(&dir, "t").unwrap();
        let made = std::fs::read_to_string(s.path()).expect("the list is made when it is opened");
        assert!(made.lines().all(|l| l.starts_with('#')) && made.lines().count() >= 2, "{made}");
        assert!(s.keep("3*2^6-1", 3, "K*2^m-1", "the Lucas–Lehmer–Riesel test").unwrap());
        assert!(!s.keep("3*2^6-1", 3, "K*2^m-1", "the Lucas–Lehmer–Riesel test").unwrap(), "the same number again");
        assert!(s.keep("3*2^5+1", 2, "K*2^m+1", "Proth's test").unwrap());
        assert_eq!(s.len(), 2);
        let text = std::fs::read_to_string(dir.join("t.singles.txt")).unwrap();
        let (head, lines): (Vec<&str>, Vec<&str>) = text.lines().partition(|l| l.starts_with('#'));
        assert!(head.iter().any(|l| l.contains("no certificate")) && head.iter().any(|l| l.contains("kt prove")), "{head:?}");
        assert_eq!(lines, ["3*2^6-1\t3\tK*2^m-1\tthe Lucas–Lehmer–Riesel test", "3*2^5+1\t2\tK*2^m+1\tProth's test"]);
        // A later session reads the list and does not write a number twice.
        let mut again = Singles::open(&dir, "t").unwrap();
        assert_eq!(again.len(), 2);
        assert!(!again.keep("3*2^5+1", 2, "K*2^m+1", "Proth's test").unwrap());
        assert!(again.keep("5*2^7+1", 3, "K*2^m+1", "Proth's test").unwrap());
        let text = std::fs::read_to_string(dir.join("t.singles.txt")).unwrap();
        assert_eq!(text.lines().filter(|l| !l.starts_with('#')).count(), 3);
        assert_eq!(text.lines().filter(|l| l.starts_with('#')).count(), head.len(), "the header is written once");
        let _ = std::fs::remove_dir_all(&dir);
    }
}
