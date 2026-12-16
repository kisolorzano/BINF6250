"""Tests for aho_corasick.py and prokaryotic_genome_simulator.py.

Run with pytest:   pytest test_aho_corasick.py -v
Or without it:     python test_aho_corasick.py

The S. aureus tests need the simulated data; make it first with:  python prokaryotic_genome_simulator.py
"""

import os  # used to build file paths
import random  # used for the random comparison tests
import tempfile  # used to write small temporary FASTA files

from aho_corasick import (AhoCorasick, BreadthFirstSearch, KmerGeneDetector, naive_search,  # classes and search
                          read_fasta, read_patterns, read_sequence, reverse_complement)  # helper functions
from prokaryotic_genome_simulator import (AMR_GENES, STOP_CODONS, ProkaryoticGenomeSimulator,  # simulator pieces
                                          gc_fraction, mutate, simulate_amr_genes)  # helper functions

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")  # folder with the data files
CACHE = {}  # loaded files and screen results, so the large genomes are read and searched only once


def data_path(name):  # full path of a file in the data folder
    return os.path.join(DATA, name)  # join the folder and the file name


def load_key():  # read the AMR answer key into a dictionary keyed by gene name
    if "key" not in CACHE:  # read the file only the first time
        rows = {}  # dictionary: gene name -> row
        with open(data_path("s_aureus_simulated_with_amr_key.tsv")) as file:  # open the answer key
            header = file.readline().strip().split("\t")  # column names
            for line in file:  # one gene per line
                row = dict(zip(header, line.strip().split("\t")))  # pair each value with its column name
                rows[row["gene"]] = row  # store the row under the gene name
        CACHE["key"] = rows  # remember the result
    return CACHE["key"]  # return the answer key


def load(name):  # read a large data file once and keep it in memory
    if name not in CACHE:  # read the file only the first time
        CACHE[name] = read_fasta(data_path(name)) if name.endswith("genes.fasta") else read_sequence(data_path(name))  # genes file has several records
    return CACHE[name]  # return the cached contents


def amr_screen(genome_file, gene):  # screen one simulated genome for one AMR gene, both strands, once
    label = (genome_file, gene)  # cache key for this screen
    if label not in CACHE:  # run the screen only the first time
        detector = KmerGeneDetector(gene, load("s_aureus_amr_genes.fasta")[gene], 21)  # detector for this gene
        CACHE[label] = detector.screen_both_strands(load(genome_file))  # search both strands
    return CACHE[label]  # return the cached result


# ---------------------------------------------------------------- 1. the automaton

def test_textbook_failure_links_and_outputs():  # the classic he/she/his/hers automaton has known links
    automaton = AhoCorasick(["he", "she", "his", "hers"])  # build it
    assert automaton.fail == [0, 0, 0, 0, 1, 2, 0, 3, 0, 3]  # failure link of every state
    assert automaton.output[5] == ["she", "he"]  # the "she" state also reports "he" through its failure link
    assert sorted(automaton.search("ushers")) == [(1, "she"), (2, "he"), (2, "hers")]  # the three known matches


def test_bfs_child_shares_parent_lists():  # the BFS child must write into the parent, not into copies
    automaton = AhoCorasick(["ab"])  # tiny automaton
    bfs = BreadthFirstSearch(automaton)  # make a BFS helper for it
    assert bfs.goto is automaton.goto and bfs.fail is automaton.fail and bfs.output is automaton.output  # same objects
    assert isinstance(bfs, AhoCorasick)  # BreadthFirstSearch is a child class of AhoCorasick


def test_dna_test_data_matches_brute_force():  # the notebook's DNA example
    patterns = read_patterns(data_path("test_patterns.txt"))  # 8 patterns, including TTTT
    sequence = read_sequence(data_path("test_sequence.txt"))  # 51-base sequence
    automaton = AhoCorasick(patterns)  # build the automaton
    assert sorted(automaton.search(sequence)) == sorted(naive_search(patterns, sequence))  # same as brute force
    summary = automaton.count_matches(sequence)  # grouped results
    assert sum(result["count"] for result in summary.values()) == 25  # 25 matches in total
    assert summary["GATTACA"]["positions"] == [5, 38]  # known positions of GATTACA
    assert summary["ACA"]["count"] == 4  # ACA inside GATTACA is found through the output links
    assert summary["TTTT"] == {"count": 0, "positions": []}  # a pattern that never occurs


def test_no_match_cases():  # the four no-match cases from the notebook
    automaton = AhoCorasick(read_patterns(data_path("test_patterns.txt")))  # DNA patterns
    for text in ["CCCCCCCC", "", "xyz!?", "GATTAC"]:  # no patterns, empty text, foreign characters, almost-match (GATTACA minus one letter)
        assert automaton.search(text) == [], f"no match expected in {text!r}"  # nothing found
        assert all(result["count"] == 0 for result in automaton.count_matches(text).values())  # every count is zero


def test_random_texts_match_brute_force():  # many random cases compared with the brute-force search
    rng = random.Random(1)  # fixed seed so the test is repeatable
    for _ in range(300):  # 300 random cases
        patterns = list({"".join(rng.choices("ACGT", k=rng.randint(1, 6))) for _ in range(rng.randint(1, 8))})  # unique random patterns
        text = "".join(rng.choices("ACGT", k=rng.randint(0, 200)))  # random text
        assert sorted(AhoCorasick(patterns).search(text)) == sorted(naive_search(patterns, text))  # same results


# ---------------------------------------------------------------- 2. the k-mer gene detector (notebook section 7)

def test_detector_positive_negative_and_mutation():  # the blaTEM-1 fragment tests from the notebook
    gene = read_sequence(data_path("test_resistance_gene.txt"))  # 120-base fragment
    with_gene = read_sequence(data_path("test_bacteria_with_gene.txt"))  # gene inserted at 850
    without_gene = read_sequence(data_path("test_bacteria_without_gene.txt"))  # negative control
    detector = KmerGeneDetector("blaTEM-1 (fragment)", gene, 21)  # 100 k-mers
    assert len(detector.patterns) == 100  # 120 - 21 + 1
    positive = detector.screen(with_gene)  # positive test
    assert positive["detected"] and positive["coverage"] == 1.0 and positive["gene_start"] == [850]  # found in full at 850
    negative = detector.screen(without_gene)  # negative test
    assert not negative["detected"] and negative["total_hits"] == 0 and negative["gene_start"] == []  # nothing found
    position = 850 + 60  # change one base in the middle of the gene
    mutated = with_gene[:position] + ("A" if with_gene[position] != "A" else "G") + with_gene[position + 1:]  # point mutation
    result = detector.screen(mutated)  # mutation test
    assert result["kmers_found"] == 79 and result["detected"]  # 21 k-mers lost, still above the 70% threshold
    assert result["gene_start"] == [850]  # start is still found


def test_detector_finds_gene_start_when_first_kmer_is_mutated():  # start is worked out from the first k-mer that matches
    gene = read_sequence(data_path("test_resistance_gene.txt"))  # 120-base fragment
    genome = read_sequence(data_path("test_bacteria_with_gene.txt"))  # gene at 850
    mutated = genome[:850] + ("A" if genome[850] != "A" else "G") + genome[851:]  # change the gene's first base
    result = KmerGeneDetector("blaTEM-1", gene, 21).screen(mutated)  # screen
    assert result["kmers_found"] == 99 and result["gene_start"] == [850]  # only the first k-mer is lost


def test_reverse_strand_gene_is_found():  # a gene stored on the reverse strand
    gene = read_sequence(data_path("test_resistance_gene.txt"))  # 120-base fragment
    background = read_sequence(data_path("test_bacteria_without_gene.txt"))  # random DNA without the gene
    genome = background[:500] + reverse_complement(gene) + background[500:]  # insert the gene on the other strand
    detector = KmerGeneDetector("blaTEM-1", gene, 21)  # detector
    assert not detector.screen(genome)["detected"]  # the forward strand alone misses it
    result = detector.screen_both_strands(genome)  # search both strands
    assert result["detected"] and result["strand"] == "-" and result["gene_start"] == [500]  # found at 500 on the - strand


def test_reverse_complement():  # the other strand of a short sequence
    assert reverse_complement("ATGCCN") == "NGGCAT"  # reversed and paired
    assert reverse_complement(reverse_complement("GATTACA")) == "GATTACA"  # doing it twice gives the original


def test_read_fasta_several_records():  # FASTA reader with wrapped lines and two records
    with tempfile.TemporaryDirectory() as folder:  # temporary folder that is deleted afterwards
        path = os.path.join(folder, "two.fasta")  # file path
        with open(path, "w") as file:  # write a small FASTA file
            file.write(">one first gene\nACGT\nacgt\n\n>two\nTTTT\n")  # two records, one lowercase line, one blank line
        assert read_fasta(path) == {"one": "ACGTACGT", "two": "TTTT"}  # names and joined uppercase sequences
        assert read_sequence(path) == "ACGTACGTTTTT"  # read_sequence joins everything after dropping headers


# ---------------------------------------------------------------- 3. the genome simulator

def make_small_simulator(seed):  # a small genome with S. aureus settings, quick to build
    return ProkaryoticGenomeSimulator("small", 200000, 0.329, 0.84, 840, seed)  # 200 kb genome


def test_simulator_is_repeatable():  # the same seed must give the same genome
    first = make_small_simulator(5).simulate()  # first run
    second = make_small_simulator(5).simulate()  # second run with the same seed
    third = make_small_simulator(6).simulate()  # run with a different seed
    assert first == second and first != third  # same seed same genome, new seed new genome


def test_simulator_length_gc_and_gene_structure():  # the genome has the requested features
    simulator = make_small_simulator(11)  # small simulator
    genome = simulator.simulate()  # build the genome
    assert len(genome) == 200000  # exact length
    assert abs(gc_fraction(genome) - 0.329) < 0.005  # GC content within half a percent of the target
    coding = sum(gene["end"] - gene["start"] for gene in simulator.genes) / len(genome)  # coding density
    assert 0.78 < coding < 0.90  # close to the 84% target
    for gene in simulator.genes:  # check every simulated gene
        sequence = genome[gene["start"]:gene["end"]]  # the gene as stored
        if gene["strand"] == "-":  # reverse-strand genes are stored complemented
            sequence = reverse_complement(sequence)  # read it in its own direction
        codons = [sequence[i:i + 3] for i in range(0, len(sequence), 3)]  # split into codons
        assert len(sequence) % 3 == 0 and codons[0] == "ATG" and codons[-1] in STOP_CODONS  # start, whole codons, stop
        assert not any(codon in STOP_CODONS for codon in codons[1:-1])  # no stop codon inside the gene


def test_simulated_amr_genes():  # the three AMR gene patterns
    genes = simulate_amr_genes(8325)  # same seed as the data files
    assert list(genes) == ["mecA", "blaZ", "ermC"]  # the three genes in order
    for info in AMR_GENES:  # check each gene
        sequence = genes[info["name"]]  # its sequence
        assert len(sequence) == info["length"] and sequence.startswith("ATG") and sequence[-3:] in STOP_CODONS  # length and structure
    assert genes == load("s_aureus_amr_genes.fasta")  # the data file holds exactly these sequences


def test_mutate_changes_only_recorded_bases():  # point mutations match their record
    original = "ACGT" * 250  # 1,000 bases
    changed, mutations = mutate(original, 0.05, random.Random(3))  # about 50 mutations
    assert len(changed) == len(original) and len(mutations) > 0  # same length, some changes
    differences = [(i, a, b) for i, (a, b) in enumerate(zip(original, changed)) if a != b]  # every changed base
    assert differences == mutations  # exactly the recorded changes


# ---------------------------------------------------------------- 4. AMR screen on the simulated S. aureus data

def test_answer_key_matches_genome_file():  # each AMR gene sits in the genome where the key says
    genome = load("s_aureus_simulated_with_amr.fasta")  # AMR genome
    genes = load("s_aureus_amr_genes.fasta")  # gene patterns
    for name, row in load_key().items():  # one gene at a time
        stored = genome[int(row["start"]):int(row["end"])]  # the inserted bases
        if row["strand"] == "-":  # reverse-strand gene
            stored = reverse_complement(stored)  # read it in its own direction
        expected = list(genes[name])  # the pattern, as a list so mutations can be applied
        if row["mutations"] != "none":  # this gene was mutated
            for change in row["mutations"].split(","):  # each change looks like "19:T>C"
                offset, bases = change.split(":")  # split the offset from the bases
                expected[int(offset)] = bases.split(">")[1]  # apply the new base
        assert stored == "".join(expected), f"{name} is not where the key says"  # the genome matches the key


def test_reference_genome_has_no_amr_genes():  # the reference is the negative control
    for gene in ["mecA", "blaZ", "ermC"]:  # every AMR gene
        result = amr_screen("s_aureus_simulated_reference.fasta", gene)  # screen both strands
        assert not result["detected"] and result["kmers_found"] == 0, f"{gene} should not be in the reference"  # nothing found


def test_amr_genome_exact_genes_found_at_key_positions():  # mecA (+ strand) and blaZ (- strand)
    key = load_key()  # answer key
    for gene in ["mecA", "blaZ"]:  # the two exact copies
        result = amr_screen("s_aureus_simulated_with_amr.fasta", gene)  # screen both strands
        assert result["detected"] and result["coverage"] == 1.0, f"{gene} should be found in full"  # every k-mer found
        assert result["strand"] == key[gene]["strand"], f"{gene} is on the wrong strand"  # correct strand
        assert result["gene_start"] == [int(key[gene]["start"])], f"{gene} is in the wrong place"  # correct position


def test_amr_genome_mutated_ermC():  # ermC carries about 1% point mutations
    key = load_key()["ermC"]  # answer key row
    genome = load("s_aureus_simulated_with_amr.fasta")  # AMR genome
    copy_in_genome = genome[int(key["start"]):int(key["end"])]  # the mutated gene as inserted (+ strand)
    detector = KmerGeneDetector("ermC", load("s_aureus_amr_genes.fasta")["ermC"], 21)  # detector for the clean pattern
    surviving = sum(1 for kmer in detector.patterns if kmer in copy_in_genome)  # k-mers the mutations did not touch
    result = amr_screen("s_aureus_simulated_with_amr.fasta", "ermC")  # screen both strands
    assert key["mutations"] != "none" and result["coverage"] < 1.0  # some k-mers were lost
    assert result["kmers_found"] == surviving  # exactly the untouched k-mers are found
    assert result["detected"] and result["gene_start"] == [int(key["start"])]  # still detected, at the right place


def run_all_tests():  # run every test without pytest
    tests = [(name, value) for name, value in globals().items() if name.startswith("test_") and callable(value)]  # all test functions
    failed = 0  # number of failed tests
    for name, test in tests:  # run them in file order
        try:  # catch failures so the rest still run
            test()  # run the test
            print(f"PASS  {name}")  # report success
        except Exception as error:  # the test failed or crashed
            failed += 1  # count it
            print(f"FAIL  {name}: {error!r}")  # report the failure
    print(f"\n{len(tests) - failed} passed, {failed} failed")  # summary line
    return failed  # number of failures, used as the exit code


if __name__ == "__main__":  # only run the tests when the file is run directly
    raise SystemExit(run_all_tests())  # exit code 0 means every test passed
