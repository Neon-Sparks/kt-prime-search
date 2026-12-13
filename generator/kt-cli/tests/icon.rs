//! The program's icon (1.1.0): on Windows `kt.exe` carries the images of `icons/kt/windows/kt.ico` as its own
//! resources, so the taskbar, the file manager and the Start-menu entries show the icon without a separate file.

#![cfg(windows)]

use std::path::Path;

/// The images of an .ico file: (width, height, the image's bytes). A width or height of 0 in the file means 256.
fn ico_images(ico: &[u8]) -> Vec<(u32, u32, &[u8])> {
    assert_eq!(&ico[..4], &[0, 0, 1, 0], "an .ico file begins 00 00 01 00");
    let count = usize::from(u16::from_le_bytes([ico[4], ico[5]]));
    (0..count)
        .map(|i| {
            let e = &ico[6 + 16 * i..22 + 16 * i];
            let size = u32::from_le_bytes([e[8], e[9], e[10], e[11]]) as usize;
            let at = u32::from_le_bytes([e[12], e[13], e[14], e[15]]) as usize;
            let side = |b: u8| if b == 0 { 256 } else { u32::from(b) };
            (side(e[0]), side(e[1]), &ico[at..at + size])
        })
        .collect()
}

fn holds(hay: &[u8], needle: &[u8]) -> bool {
    hay.windows(needle.len()).any(|w| w == needle)
}

#[test]
fn the_program_carries_its_icon() {
    let ico = std::fs::read(Path::new(env!("CARGO_MANIFEST_DIR")).join("../../icons/kt/windows/kt.ico")).expect("the icon file");
    let images = ico_images(&ico);
    let sizes: Vec<u32> = images.iter().map(|i| i.0).collect();
    for want in [16, 32, 48, 256] {
        assert!(sizes.contains(&want), "the icon file has no image of {want} px: {sizes:?}");
    }
    let exe = std::fs::read(env!("CARGO_BIN_EXE_kt")).expect("the program");
    for (w, h, data) in images {
        assert!(holds(&exe, data), "kt.exe does not carry the icon's image of {w} x {h} px");
    }
}
