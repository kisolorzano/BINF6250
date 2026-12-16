# Project Overview

## Project summary:

### Research question
Can the Aho-Corasick algorithm be used to detect known antibiotic resistant genes in *Staphylococcus aureus*? 

### Algorithm and algorithm class
Algorithm: Aho-Corasick 
Algorithm Class: Combinatorial Algorithms 

### Data and Main Outputs

**Data** 
```
|── data/
    ├── test_patterns.txt, test_sequence.txt                  # small DNA example
    ├── test_resistance_gene.txt                              # blaTEM-1 fragment
    ├── test_bacteria_with_gene.txt, test_bacteria_without_gene.txt
    ├── s_aureus_simulated_reference.fasta                    # simulated genome, no resistance genes
    ├── s_aureus_simulated_reference_genes.tsv                # its gene list
    ├── s_aureus_amr_genes.fasta                              # mecA, blaZ, ermC patterns
    ├── s_aureus_simulated_with_amr.fasta                     # genome with the three genes inserted
    └── s_aureus_simulated_with_amr_key.tsv                   # answer key of resulted outputs
```    
**Outputs** 

__Textbook/ Toy Dataset__

Command Line Code: ```python aho-corasick.py textbook```

```
=================================================================
1. Textbook example: he, she, his, hers in 'ushers'
=================================================================
state | goto edges                     | fail | output
-----------------------------------------------------------------
    0 | h->1, s->3                     |    0 | []
    1 | e->2, i->6                     |    0 | []
    2 | r->8                           |    0 | ['he']
    3 | h->4                           |    0 | []
    4 | e->5                           |    1 | []
    5 |                                |    2 | ['she', 'he']
    6 | s->7                           |    0 | []
    7 |                                |    3 | ['his']
    8 | s->9                           |    0 | []
    9 |                                |    3 | ['hers']

pattern    | count | positions
---------------------------------------------
he         |     1 | [2]
she        |     1 | [1]
his        |     0 | not found
hers       |     1 | [2]
---------------------------------------------
total      |     3 |
```

__Small DNA Example___

Command Line Code: ```python aho-corasick.py dna```

```
=================================================================
2. DNA test data
=================================================================
sequence: CCATGGATTACAGCTAGCATGACATTGATGCATAGGCTGATTACACATGCC

pattern    | count | positions
---------------------------------------------
ATG        |     4 | [2, 18, 27, 46]
TGA        |     3 | [19, 25, 37]
TAG        |     2 | [14, 32]
GATTACA    |     2 | [5, 38]
ACA        |     4 | [9, 21, 42, 44]
CAT        |     5 | [1, 17, 22, 30, 45]
GC         |     5 | [12, 16, 29, 35, 48]
TTTT       |     0 | not found
---------------------------------------------
total      |    25 |
agrees with brute-force search: True
```

__Simulated Reference *S. aureus* data___

Command Line Code: ```python aho-corasick.py reference```
```
=================================================================
3. AMR gene screen (k-mer search, both strands)
=================================================================
--- s_aureus_simulated_reference.fasta (2,821,361 bases) ---
gene   |  k-mers found | coverage | strand |      start | detected
mecA   |        0/1987 |     0.0% |      + |          - | NO
blaZ   |         0/826 |     0.0% |      + |          - | NO
ermC   |         0/715 |     0.0% |      + |          - | NO

__Simulated Reference *S. aureus* with AMR genes___

Command Line Code: ```python aho-corasick.py with_amr```

=================================================================
3. AMR gene screen (k-mer search, both strands)
=================================================================
--- s_aureus_simulated_with_amr.fasta (2,824,949 bases) ---
gene   |  k-mers found | coverage | strand |      start | detected
mecA   |     1987/1987 |   100.0% |      + |     694484 | YES
blaZ   |       826/826 |   100.0% |      - |    1421061 | YES
ermC   |       653/715 |    91.3% |      + |    2124523 | YES
```

__Simulated Reference *S. aureus* Genome and with AMR genes___

Command Line Code: ```python aho-corasick.py amr```

```
=================================================================
3. AMR gene screen (k-mer search, both strands)
=================================================================
--- s_aureus_simulated_reference.fasta (2,821,361 bases) ---
gene   |  k-mers found | coverage | strand |      start | detected
mecA   |        0/1987 |     0.0% |      + |          - | NO
blaZ   |         0/826 |     0.0% |      + |          - | NO
ermC   |         0/715 |     0.0% |      + |          - | NO

--- s_aureus_simulated_with_amr.fasta (2,824,949 bases) ---
gene   |  k-mers found | coverage | strand |      start | detected
mecA   |     1987/1987 |   100.0% |      + |     694484 | YES
blaZ   |       826/826 |   100.0% |      - |    1421061 | YES
ermC   |       653/715 |    91.3% |      + |    2124523 | YES
```

__Final___

Command Line Code: ```python aho-corasick.py ```
```
=================================================================
1. Textbook example: he, she, his, hers in 'ushers'
=================================================================
state | goto edges                     | fail | output
-----------------------------------------------------------------
    0 | h->1, s->3                     |    0 | []
    1 | e->2, i->6                     |    0 | []
    2 | r->8                           |    0 | ['he']
    3 | h->4                           |    0 | []
    4 | e->5                           |    1 | []
    5 |                                |    2 | ['she', 'he']
    6 | s->7                           |    0 | []
    7 |                                |    3 | ['his']
    8 | s->9                           |    0 | []
    9 |                                |    3 | ['hers']

pattern    | count | positions
---------------------------------------------
he         |     1 | [2]
she        |     1 | [1]
his        |     0 | not found
hers       |     1 | [2]
---------------------------------------------
total      |     3 |

=================================================================
2. DNA test data
=================================================================
sequence: CCATGGATTACAGCTAGCATGACATTGATGCATAGGCTGATTACACATGCC

pattern    | count | positions
---------------------------------------------
ATG        |     4 | [2, 18, 27, 46]
TGA        |     3 | [19, 25, 37]
TAG        |     2 | [14, 32]
GATTACA    |     2 | [5, 38]
ACA        |     4 | [9, 21, 42, 44]
CAT        |     5 | [1, 17, 22, 30, 45]
GC         |     5 | [12, 16, 29, 35, 48]
TTTT       |     0 | not found
---------------------------------------------
total      |    25 |
agrees with brute-force search: True

=================================================================
3. AMR gene screen (k-mer search, both strands)
=================================================================
--- s_aureus_simulated_reference.fasta (2,821,361 bases) ---
gene   |  k-mers found | coverage | strand |      start | detected
mecA   |        0/1987 |     0.0% |      + |          - | NO
blaZ   |         0/826 |     0.0% |      + |          - | NO
ermC   |         0/715 |     0.0% |      + |          - | NO

--- s_aureus_simulated_with_amr.fasta (2,824,949 bases) ---
gene   |  k-mers found | coverage | strand |      start | detected
mecA   |     1987/1987 |   100.0% |      + |     694484 | YES
blaZ   |       826/826 |   100.0% |      - |    1421061 | YES
ermC   |       653/715 |    91.3% |      + |    2124523 | YES
```

## Installation / Setup

**Environment Set-Up**
```
aho_corasick_project/
├── aho_corasick.py                    # the algorithm and the demo
├── prokaryotic_genome_simulator.py    # makes the simulated S. aureus data
├── test_aho_corasick.py               # the 18 tests
└── data/
    ├── test_patterns.txt, test_sequence.txt                  # small DNA example
    ├── test_resistance_gene.txt                              # blaTEM-1 fragment
    ├── test_bacteria_with_gene.txt, test_bacteria_without_gene.txt
    ├── s_aureus_simulated_reference.fasta                    # simulated genome, no resistance genes
    ├── s_aureus_simulated_reference_genes.tsv                # its gene list
    ├── s_aureus_amr_genes.fasta                              # mecA, blaZ, ermC patterns
    ├── s_aureus_simulated_with_amr.fasta                     # genome with the three genes inserted
    └── s_aureus_simulated_with_amr_key.tsv                   # answer key
```
**Dependencies** 
1. Python 3.13.7
2. Pytest (Optional) 

**Instructions** 
1. Use the following commands to download Pytest: ```pip install pytest```

## Quick Start

To run the textbook example: 
1. Download the zip file of the code and datasets labeled "Aho_Corasick_Project.zip"
2. Check the environment set-up that all of the correct Python files and data is present.
   * Data should be located in a separate repository labeled ```/data``` for the remaining examples.
   * Note: The textbook example does not require separate data files, this is embedded into the code. 
  * Python Script, located in the folder ```Aho_Corasick_Project```: ```aho_corasick.py``` 
3. Run the ```aho_corasick.py``` Python script in the terminal with the command: ```python aho_corasick.py textbook```
  * This runs the toy dataset example of the algorithm using the word "ushers".
  * Expected output of this can be viewed above. 

**Output**: 
The expected output is a summary table of the word "ushers" to detect the patterns "he", "she", "hers", and "his". Each node is represented by the ```state``` column, the edges are represented by the ```goto edges``` column, the failure or suffix links are represented by ```fail``` column and the output is represented in the last column. A visual output can be viewed above. 

## Usage and Options

### Python Scripts 
| Name | Function | 
| --- | --- | 
| ```aho_corasick.py``` | The main script for running the Aho-Corasick algorithm. | 
| ```prokaryotic_genome_simulator.py``` | A script for generating random data to simulate prokaryotic genomes. | 
| ```test_aho_corasick.py``` | A script for tests to ensure that each step runs correctly. | 

### Command Line Examples 

| Command Line | Function | 
| --- | --- | 
| ```python aho-corasick.py textbook``` | To run the textbook example, provided by online resources. |
| ```python aho-corasick.py dna``` | To test the algorithm to utilize DNA sequences. | 
| ```python aho-corasick.py reference``` | To run the *S. aureus* genome and test if there are any patterns in the reference. | 
| ```python aho-corasick.py with_amr``` | To test the *S. aureus* genome and test if there are any patterns in genome with AMR genes |
| ```python aho-corasick.py amr``` | To create a combined visual between both the reference and the AMR positive genes. | 
| ```python aho-corasick.py ``` | To run the entire script with all of the data |


## Limitations and Assumptions

**Assumptions**
Key Assumptions:
  * All sequences are uppercase and ambiguous nucleotides are removed.
  * Resistance gene sequences are corrected annotated.
  * Exact sequence matching is used.Expand commentComment on line R20
  * The trie has a single root node.
  * The patterns being searched are inserted into the trie prior to searching.
  * Several genes may match at the same genomic position.
  * The genome being scanned is being treated as one large string.

**Limitations** 
A few limitations is that the project is run strictly on synthetic and simulated data. The input requires many data files and that each must be known prior to the search. This serves more as a validation algorithm than a discovery. An important next step would be to think about optimization and scalability. Learning how to handle larger datasets by stress testing and alotting more time to understand run time is crucial, especially because there is a delay in producing an output using only prokaryotic genomes. 

This algorithm will be unreliable if there are mutations and errors in any part of the data as this algorithm relies on definitive accuracy. Prokaryotes mutate much faster than eukaryotes so it is prone to new variants, which can make this code difficult to identify accurate positions and matches. An important limitation to remember her is to use known reference sequences that have been validated by other research to ensure the most accurate results. 


## Evidence of Correctness

**Visualization Help**
To test the code, and visually analyze what the code is doing structurally, refer to this visualizer tool: https://kenneth-ye.github.io/AhoCorasick-Algorithm-Visualizer/

__Directions__: 
1. Open the Visualizer Tool
2. Input the Patterns (Substrings): "he", "she", "hers", and "his"
3. Input the Main String: "ushers"
4. Click "Search and Visualize!"
5. Watch the visualizer utilize the Aho-Corasick algorithm to find patterns in a large string.

**Collaborator's Validation**
There are a variety of tools on Github and online that utilize the Aho-Corasick algorithm. Here are a few that I used on the toy data-set: 
* pyahocorasick GitHub: https://github.com/WojciechMula/pyahocorasick
* Affluidity: https://afluidity.com/algorithm-atlas/algorithms/aho-corasick/ 
