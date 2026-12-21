# Synthetic address extraction example

This is a small synthetic extraction set. It is not a pilot and it is not a startup export.

Each row asks for a JSON record with `city` and `pin`. The human label is that record. `eval.yaml` uses `json_record`, which compares each output with that row's own expected record. The older `json_fields` check still compares every output with one object in `eval.yaml`.

The candidates here are local rules that emit JSON. They need no GPU and no API key.

```bash
python3 -m pip install -e .
pord init /tmp/pord-extraction --name extraction
cd /tmp/pord-extraction
# copy the files from examples/extraction-address into this folder, then:
pord import logs.jsonl --map mapping.yaml
pord task --id address-extraction --tag route=extract-address
pord labels --task address-extraction --from labels.csv
cp eval.yaml tasks/address-extraction/eval.yaml
pord split --task address-extraction --seed 7
pord baseline --task address-extraction
pord candidates --task address-extraction --config candidates.yaml
pord report --task address-extraction
```

The report shows schema validity, per-field match, and exact match on the whole record.
