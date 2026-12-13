//! Build script of kt-cli (1.1.0): on Windows the program's icon, `icons/kt/windows/kt.ico`, is made a resource of
//! `kt.exe`, so the taskbar, the file manager and the Start-menu entries show it.
//!
//! The resource is compiled with `windres`, which the Windows GNU toolchain this project builds with brings along
//! (MSYS2's MINGW64). No crate is added for it. Where `windres` is missing or fails, the build goes on without the
//! icon and says so in a warning; the test `kt-cli/tests/icon.rs` fails then, so a release cannot lose its icon
//! unseen.

use std::env;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;

fn main() {
    println!("cargo:rerun-if-changed=build.rs");
    let ico = Path::new(&env::var("CARGO_MANIFEST_DIR").expect("set by cargo")).join("../../icons/kt/windows/kt.ico");
    println!("cargo:rerun-if-changed={}", ico.display());
    if env::var("CARGO_CFG_TARGET_OS").as_deref() != Ok("windows") {
        return;
    }
    if env::var("CARGO_CFG_TARGET_ENV").as_deref() != Ok("gnu") {
        println!("cargo:warning=kt.exe is built without its icon: only the Windows GNU toolchain is set up for it");
        return;
    }
    let out = PathBuf::from(env::var("OUT_DIR").expect("set by cargo"));
    let rc = out.join("kt_icon.rc");
    let obj = out.join("kt_icon.o");
    // A resource script takes forward slashes; a backslash in a quoted path would be an escape.
    let script = format!("1 ICON \"{}\"\n", ico.display().to_string().replace('\\', "/"));
    if let Err(e) = fs::write(&rc, script) {
        println!("cargo:warning=kt.exe is built without its icon: {}: {e}", rc.display());
        return;
    }
    let done = Command::new("windres").arg("--input").arg(&rc).arg("--output-format=coff").arg("--output").arg(&obj).output();
    match done {
        Ok(o) if o.status.success() => println!("cargo:rustc-link-arg-bins={}", obj.display()),
        Ok(o) => println!("cargo:warning=kt.exe is built without its icon: windres failed: {}", String::from_utf8_lossy(&o.stderr).trim()),
        Err(e) => println!("cargo:warning=kt.exe is built without its icon: windres did not start: {e}"),
    }
}
