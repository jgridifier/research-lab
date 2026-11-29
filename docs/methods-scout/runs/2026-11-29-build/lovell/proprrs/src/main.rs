// L2 Rust candidate: exact cyclic-shift counts for all pairs. usage: proprrs file.bin n D smin  (f64 little-endian, column-major: D columns of n)
use rayon::prelude::*;
use std::{env, fs, time::Instant};
fn main() {
    let a: Vec<String> = env::args().collect();
    let (n, d, smin): (usize, usize, usize) = (a[2].parse().unwrap(), a[3].parse().unwrap(), a[4].parse().unwrap());
    let raw = fs::read(&a[1]).unwrap();
    let u: Vec<f64> = raw.chunks_exact(8).map(|b| f64::from_le_bytes(b.try_into().unwrap())).collect();
    // doubled columns so a roll is a slice
    let mut u2 = vec![0f64; 2 * n * d];
    for j in 0..d { for t in 0..2 * n { u2[j * 2 * n + t] = u[j * n + t % n]; } }
    let t0 = Instant::now();
    let total: u64 = (0..d - 1).into_par_iter().map(|i| {
        let ui = &u2[i * 2 * n..i * 2 * n + n];
        let mut acc = 0u64;
        for j in i + 1..d {
            let vj = &u2[j * 2 * n..(j + 1) * 2 * n];
            let s0: f64 = ui.iter().zip(&vj[..n]).map(|(x, y)| x * y).sum();
            let a0 = s0.abs(); let mut c = 0u64;
            for s in smin..=n - smin {
                let x: f64 = ui.iter().zip(&vj[s..s + n]).map(|(x, y)| x * y).sum();
                if x.abs() >= a0 { c += 1; }
            }
            acc += c;
        }
        acc
    }).sum();
    println!("{{\"seconds\": {}, \"count_sum\": {}}}", t0.elapsed().as_secs_f64(), total);
}
