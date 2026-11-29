# Independent-unit planning fixture

This fixture demonstrates three independent declared units in one Bolt and four tickets.
The provider builds a record, the consumer reads its value and the archive encodes a JSON line.
Each unit imports the same [frozen executable contract](contracts/record.py) and tests its
own implementation with a local fixture. From this directory run:

```sh
python -m unittest discover -s tests/part1
python -m unittest discover -s tests/part2
python -m unittest discover -s tests/part3
```

The example plan pins the exact contract bytes. A contract change requires reviewing each unit
and updating the digest. The repository suite also runs each command with its sibling units absent.

After all three units are available, run the Bolt integration check from this directory:

```sh
python -m unittest discover -s tests/integration -v
```

The test constructs two real provider records, archives them in one JSON Lines stream,
decodes each line, and reads both values through the consumer. It checks ordering,
an empty value, a multiline Unicode value and a nested extension field. A second test
corrupts a decoded value and checks the consumer's structured error. The integration
check runs after the units join and is outside their individual ownership scopes.

The original archive fixture contained only id and value. A disposable archive that
dropped all other fields passed its two isolated tests but failed the integrated
handoff. The revised archive fixture includes nested metadata. The same mutation now
fails the isolated round-trip assertion with both sibling units absent. The two
integration checks still exercise ordering and the real boundary between units.
The offline tickets state each unit's observable behavior, including full-record
round trips for the archive.

Run the repository helper with `validate --root examples/independent-units` and
`tickets --root examples/independent-units` from the repository root. These commands are offline.
Writes are disabled and no repository is granted. Never enable the example unchanged for production.

Change a contract byte or add a dependency/overlapping owned path to see validation fail.
A successful static check does not prove code or runtime independence.
