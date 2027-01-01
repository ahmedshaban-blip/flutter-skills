# fp live check

- commit: 2b6c89fb3b2d4539ce469682bafc3fd1861316ab
- run: https://github.com/ahmedshaban-blip/flutter-skills/actions/runs/53121833058
- endpoint that drove the app: ws://127.0.0.1:38541/IMyJ-aqioFA=/ws
- candidates tried: 2
- fp snap per candidate:
    --- endpoint 1: fp snap | exit 1 | 141 chars | 313 ms
    --- endpoint 2: fp snap | exit 0 | 171 chars | 372 ms
- first failing fp command: --- endpoint 1: fp snap | exit 1 | 141 chars | 313 ms
- log lines: 138

## fp commands, one line each
```
--- endpoint 1: fp use | exit 0 | 40 chars | 58 ms
--- endpoint 1: fp snap | exit 1 | 141 chars | 313 ms
--- endpoint 2: fp use | exit 0 | 40 chars | 55 ms
--- endpoint 2: fp snap | exit 0 | 171 chars | 372 ms
--- fp use | exit 0 | 40 chars | 56 ms
--- fp snap | exit 0 | 171 chars | 348 ms
--- fp find | exit 0 | 33 chars | 56 ms
--- tap by selector | exit 0 | 140 chars | 1062 ms
--- type by selector | exit 0 | 65 chars | 1411 ms
--- fp run two steps | exit 0 | 173 chars | 804 ms
--- fp snap after run | exit 0 | 115 chars | 414 ms
--- test init | exit 0 | 872 chars | 59 ms
--- record start | exit 0 | 9 chars | 62 ms
--- back to the form | exit 0 | 147 chars | 748 ms
--- record step: submit | exit 0 | 125 chars | 1097 ms
--- record stop | exit 0 | 73 chars | 64 ms
--- replay | exit 0 | 136 chars | 1790 ms
--- state | exit 0 | 73 chars | 58 ms
```
