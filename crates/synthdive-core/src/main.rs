use std::env;
use std::fs;
use std::io::{self, Read};
use std::process;

use serde_json::json;
use synthdive_core::dsp::wavetable::Wavetable;
use synthdive_core::presets::{get_preset, list_presets};
use synthdive_core::spec::ProjectSpec;
use synthdive_core::{analyze_wav_file, render_and_write};

fn print_usage() {
    eprintln!(
        "synthdive-dsp — High-performance Rust Sound Engine CLI\n\
         Usage:\n\
         \tsynthdive-dsp render --spec <project.json|-> --out <output.wav>\n\
         \tsynthdive-dsp analyze --input <audio.wav>\n\
         \tsynthdive-dsp presets\n\
         \tsynthdive-dsp preset-spec --name <preset_name>"
    );
}

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.len() < 2 {
        print_usage();
        process::exit(1);
    }

    match args[1].as_str() {
        "render" => {
            let mut spec_path = None::<String>;
            let mut out_path = None::<String>;
            let mut i = 2;
            while i < args.len() {
                match args[i].as_str() {
                    "--spec" if i + 1 < args.len() => {
                        spec_path = Some(args[i + 1].clone());
                        i += 2;
                    }
                    "--out" if i + 1 < args.len() => {
                        out_path = Some(args[i + 1].clone());
                        i += 2;
                    }
                    _ => i += 1,
                }
            }
            let spec_p = spec_path.unwrap_or_else(|| {
                eprintln!("Missing --spec <path|->");
                process::exit(1);
            });
            let out_p = out_path.unwrap_or_else(|| {
                eprintln!("Missing --out <path.wav>");
                process::exit(1);
            });

            let raw_json = if spec_p == "-" {
                let mut buf = String::new();
                io::stdin().read_to_string(&mut buf).unwrap_or_else(|e| {
                    eprintln!("Failed reading stdin: {}", e);
                    process::exit(1);
                });
                buf
            } else {
                fs::read_to_string(&spec_p).unwrap_or_else(|e| {
                    eprintln!("Failed reading spec '{}': {}", spec_p, e);
                    process::exit(1);
                })
            };

            let project: ProjectSpec = serde_json::from_str(&raw_json).unwrap_or_else(|e| {
                eprintln!("Invalid ProjectSpec JSON: {}", e);
                process::exit(1);
            });

            match render_and_write(&project, &out_p) {
                Ok((_, analysis)) => {
                    let result = json!({
                        "status": "ok",
                        "output_path": out_p,
                        "analysis": analysis,
                    });
                    println!("{}", serde_json::to_string_pretty(&result).unwrap());
                }
                Err(e) => {
                    eprintln!("Render error: {}", e);
                    process::exit(1);
                }
            }
        }
        "analyze" => {
            let mut in_path = None::<String>;
            let mut i = 2;
            while i < args.len() {
                if args[i] == "--input" && i + 1 < args.len() {
                    in_path = Some(args[i + 1].clone());
                    i += 2;
                } else {
                    i += 1;
                }
            }
            let p = in_path.unwrap_or_else(|| {
                eprintln!("Missing --input <path.wav>");
                process::exit(1);
            });
            match analyze_wav_file(&p) {
                Ok(analysis) => {
                    println!("{}", serde_json::to_string_pretty(&analysis).unwrap());
                }
                Err(e) => {
                    eprintln!("Analyze error: {}", e);
                    process::exit(1);
                }
            }
        }
        "presets" => {
            let presets: Vec<_> = list_presets()
                .into_iter()
                .map(|(name, category, desc)| {
                    json!({ "name": name, "category": category, "description": desc })
                })
                .collect();
            let out = json!({
                "presets": presets,
                "wavetables": Wavetable::list_builtins(),
                "soundsources": [
                    "choir_pad",
                    "glass_harp",
                    "bowed_metal",
                    "crystal_bell",
                    "ethereal_strings",
                    "dark_drone"
                ]
            });
            println!("{}", serde_json::to_string_pretty(&out).unwrap());
        }
        "preset-spec" => {
            let mut name = None::<String>;
            let mut i = 2;
            while i < args.len() {
                if args[i] == "--name" && i + 1 < args.len() {
                    name = Some(args[i + 1].clone());
                    i += 2;
                } else {
                    i += 1;
                }
            }
            let n = name.unwrap_or_else(|| {
                eprintln!("Missing --name <preset_name>");
                process::exit(1);
            });
            match get_preset(&n) {
                Some(patch) => {
                    println!("{}", serde_json::to_string_pretty(&patch).unwrap());
                }
                None => {
                    eprintln!("Unknown preset '{}'", n);
                    process::exit(1);
                }
            }
        }
        _ => {
            print_usage();
            process::exit(1);
        }
    }
}
