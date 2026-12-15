# motec-std-to-pro

Convert MoTeC i2 **Standard** `.ld` log files so they open in **i2 Pro**.

MoTeC i2 Pro only opens logs that were recorded with the Pro Analysis upgrade (or that have been produced as Pro-enabled). This tool fully reads a Standard log with the community [ldparser](https://github.com/gotzl/ldparser) library and rewrites it with the Pro logging flag set.

## Requirements

- Python 3.8+
- numpy

```bash
pip install -r requirements.txt
```

`ldparser.py` is vendored in this repo (GPL-3.0). No extra install step is required for it.

## Usage

```bash
# Single file → writes input_pro.ld next to the original
python motec_std_to_pro.py session.ld

# Explicit output path
python motec_std_to_pro.py session.ld -o session_pro.ld

# Whole folder
python motec_std_to_pro.py ./logs/ -o ./pro_logs/

# Multiple files
python motec_std_to_pro.py a.ld b.ld -o ./out/
```

Matching `.ldx` sidecar files (if present next to the `.ld`) are copied to the output location automatically.

## Notes / limitations

- Works by re-serializing the log. Channel data and names are preserved; some header fields (e.g. device type string) may show as the values written by ldparser rather than the original logger.
- Not an official MoTeC tool. The supported ways to open Standard logs in i2 Pro are:
  - Pro Analysis upgrade on the logger/ECU that recorded the data, or
  - MoTeC Feature Licence **Open MoTeC Standard Log Files** (#22011) on the analysis PC.
- Tested with C185 logs. If a particular file fails, open an issue with the device type and i2 version.

## License

This project is released under the **GNU GPL v3**, the same license as [gotzl/ldparser](https://github.com/gotzl/ldparser), which is included here.

Not affiliated with MoTeC.
