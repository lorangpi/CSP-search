This directory contains the following materials:

[1] CSP_search.py : the main file.

[2] node_class.py : A file containing the classes of the Variables and the Nodes in the search.

[3] utils: all utils functions

[4] InputData Folder



To run the CSP Search algorithm:

python3 CSP_search.py xword01.txt dictionary_small.txt             : No Preprocessing
python3 CSP_search.py xword01.txt dictionary_small.txt qeqw        : Preprocessing with Arc Consistency (qeqw can be replaced by anything else)

#In some versions, "python3 ..." can be replaced with "python...".