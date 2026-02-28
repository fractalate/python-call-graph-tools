```
cgt.py

setup:

  pip install pyan3 pydot

examples:

  pyan3 example.py --dot | dot -Tsvg -o out.svg
  pyan3 example.py --dot | python3 cgt.py -a example__level_3 | dot -Tsvg -o out.svg
  pyan3 example.py --dot | python3 cgt.py -d example__level_3 | dot -Tsvg -o out.svg
```
