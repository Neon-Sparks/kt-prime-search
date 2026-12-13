//! The time a hunt takes before its first sieve step, by step (1.1.0): the processor's timings, the graphics card's
//! check and its trial. On 13 Dec 2026 one hunt took two minutes to begin and nothing it wrote said where they
//! went; from now on a hunt says it in one line and in the `startup` event.

use std::sync::Mutex;
use std::time::Instant;

/// The steps so far, each with its seconds, and the moment the last one ended.
pub struct Startup {
    began: Instant,
    last: Instant,
    steps: Vec<(String, f64)>,
}

impl Startup {
    pub fn at(now: Instant) -> Startup {
        Startup { began: now, last: now, steps: Vec::new() }
    }

    /// The step `what` ended at `now`: its time is the time since the step before it (or the beginning). A step
    /// named twice (two members checked on the card) is one entry with the times added.
    pub fn step_at(&mut self, what: &str, now: Instant) {
        let secs = now.saturating_duration_since(self.last).as_secs_f64();
        self.last = now;
        match self.steps.iter_mut().find(|(w, _)| w == what) {
            Some((_, s)) => *s += secs,
            None => self.steps.push((what.to_string(), secs)),
        }
    }

    /// The whole time to `now` and the steps; what no step names is given as "other".
    pub fn report_at(&self, now: Instant) -> (f64, Vec<(String, f64)>) {
        let total = now.saturating_duration_since(self.began).as_secs_f64();
        let named: f64 = self.steps.iter().map(|(_, s)| s).sum();
        let mut steps = self.steps.clone();
        if total - named >= 0.05 {
            steps.push(("other".to_string(), total - named));
        }
        (total, steps)
    }
}

/// The line for people: `start-up took 10.4 s: processor timing 1.7 s, graphics card check 0.2 s, ...`; a step
/// under a twentieth of a second is not named.
pub fn words(total: f64, steps: &[(String, f64)]) -> String {
    let parts: Vec<String> = steps.iter().filter(|(_, s)| *s >= 0.05).map(|(w, s)| format!("{w} {s:.1} s")).collect();
    if parts.is_empty() {
        format!("start-up took {total:.1} s")
    } else {
        format!("start-up took {total:.1} s: {}", parts.join(", "))
    }
}

static RUN: Mutex<Option<Startup>> = Mutex::new(None);

/// The program began (first line of `main`).
pub fn begin() {
    *RUN.lock().unwrap() = Some(Startup::at(Instant::now()));
}

/// A start-up step ended now (nothing where [`begin`] was not called, as in the crate's own tests).
pub fn step(what: &str) {
    if let Some(s) = RUN.lock().unwrap().as_mut() {
        s.step_at(what, Instant::now());
    }
}

/// The whole start-up time until now and its steps, once: None after the first call or without [`begin`].
pub fn take() -> Option<(f64, Vec<(String, f64)>)> {
    RUN.lock().unwrap().take().map(|s| s.report_at(Instant::now()))
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::time::Duration;

    #[test]
    fn steps_take_the_time_since_the_step_before() {
        let t0 = Instant::now();
        let at = |s: f64| t0 + Duration::from_secs_f64(s);
        let mut s = Startup::at(t0);
        s.step_at("processor timing", at(1.5));
        s.step_at("graphics card check", at(1.75));
        s.step_at("graphics card trial", at(10.0));
        s.step_at("graphics card check", at(10.5));
        let (total, steps) = s.report_at(at(12.0));
        assert!((total - 12.0).abs() < 1e-9);
        let named: Vec<(&str, f64)> = steps.iter().map(|(w, x)| (w.as_str(), (x * 100.0).round() / 100.0)).collect();
        assert_eq!(named, [("processor timing", 1.5), ("graphics card check", 0.75), ("graphics card trial", 8.25), ("other", 1.5)]);
        assert_eq!(
            words(total, &steps),
            "start-up took 12.0 s: processor timing 1.5 s, graphics card check 0.8 s, graphics card trial 8.2 s, other 1.5 s"
        );
        // A step under a twentieth of a second is left out of the line (it stays in the report).
        let quick = [("processor timing".to_string(), 0.01), ("graphics card trial".to_string(), 3.0)];
        assert_eq!(words(3.01, &quick), "start-up took 3.0 s: graphics card trial 3.0 s");
        // Nothing left over, nothing named.
        let (total, steps) = Startup::at(t0).report_at(at(0.01));
        assert_eq!(words(total, &steps), "start-up took 0.0 s");
    }
}
