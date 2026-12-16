"""Aho-Corasick string matching for DNA, converted from the aho_corasick.ipynb notebook.

Run the demo:            python aho_corasick.py
Screen your own data:    python aho_corasick.py GENOME.fasta GENES.fasta

The demo runs every component of the algorithm in order:
  1. the textbook example (he, she, his, hers in "ushers")
  2. the small DNA test data
  3. a k-mer screen for antibiotic resistance (AMR) genes in the simulated S. aureus genomes
"""

import os  # used to build file paths relative to this script
import sys  # used to read command-line arguments
from collections import deque  # double-ended queue with fast pops from the left, ideal for BFS


DATA_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")  # folder that holds the data files


class AhoCorasick:  # parent class that holds the whole automaton
    """Find all occurrences of many patterns in a text in a single pass."""  # short description of the class

    def __init__(self, patterns):  # constructor receives a list of pattern strings
        self.patterns = patterns  # keep the original patterns for reference
        self.goto = [{}]  # goto[0] is the root state; it starts with no outgoing edges
        self.fail = [0]  # the root's failure link points to itself (state 0)
        self.output = [[]]  # the root state matches no pattern, so its output list is empty
        self.build_trie()  # step 1: insert every pattern into the trie
        self.build_failure_links()  # step 2: compute failure links with the BFS child class

    def add_state(self):  # helper that creates one new empty state
        self.goto.append({})  # new state starts with no outgoing edges
        self.fail.append(0)  # default failure link is the root until BFS sets it
        self.output.append([])  # new state has no matching patterns yet
        return len(self.goto) - 1  # the new state's number is its index in the lists

    def build_trie(self):  # step 1: build the goto function (the trie)
        for pattern in self.patterns:  # insert one pattern at a time
            current = 0  # always start inserting from the root
            for char in pattern:  # walk through the pattern character by character
                if char not in self.goto[current]:  # no edge exists yet for this character
                    self.goto[current][char] = self.add_state()  # create a new state and connect it
                current = self.goto[current][char]  # move down to the child state
            self.output[current].append(pattern)  # the last state reached marks the end of this pattern

    def build_failure_links(self):  # step 2: delegate failure-link construction to the child class
        bfs = BreadthFirstSearch(self)  # create the BFS helper and give it this automaton
        bfs.run()  # run BFS; it fills in self.fail and extends self.output in place

    def search(self, text):  # step 3: scan the text and collect all matches
        matches = []  # list of (start_index, pattern) tuples
        current = 0  # begin at the root state
        for index, char in enumerate(text):  # read the text one character at a time
            while current != 0 and char not in self.goto[current]:  # no goto edge for this character
                current = self.fail[current]  # fall back along the failure link
            current = self.goto[current].get(char, 0)  # follow the edge, or stay at root if none exists
            for pattern in self.output[current]:  # every pattern that ends at this state is a match
                start = index - len(pattern) + 1  # compute where the match begins in the text
                matches.append((start, pattern))  # record the match
        return matches  # return all matches found

    def count_matches(self, text):  # search the text and group the results by pattern
        summary = {}  # dictionary: pattern -> {"count": number, "positions": list of start indexes}
        for pattern in self.patterns:  # give every pattern an entry, even ones that are never found
            summary[pattern] = {"count": 0, "positions": []}  # start each pattern at zero matches
        for start, pattern in self.search(text):  # loop over every (start, pattern) match from the search
            summary[pattern]["count"] += 1  # increase the match count for this pattern
            summary[pattern]["positions"].append(start)  # store where this match begins
        return summary  # return the grouped results

    def show_results(self, text):  # print positions and match counts in one table
        summary = self.count_matches(text)  # get the grouped results for this text
        total = 0  # running total of all matches across all patterns
        print(f"{'pattern':<10} | {'count':>5} | positions")  # table header
        print("-" * 45)  # separator line under the header
        for pattern, result in summary.items():  # one row per pattern, in the original pattern order
            positions = result["positions"] if result["count"] > 0 else "not found"  # show a message for zero matches
            print(f"{pattern:<10} | {result['count']:>5} | {positions}")  # print the row
            total += result["count"]  # add this pattern's count to the total
        print("-" * 45)  # separator line before the total
        print(f"{'total':<10} | {total:>5} |")  # print the total number of matches
        return summary  # return the results so they can also be used in code

    def show_automaton(self):  # print the automaton so its structure is easy to inspect
        print(f"{'state':>5} | {'goto edges':<30} | {'fail':>4} | output")  # table header
        print("-" * 65)  # separator line under the header
        for state in range(len(self.goto)):  # visit every state in numeric order
            edges = ", ".join(f"{c}->{s}" for c, s in self.goto[state].items())  # format the goto edges
            print(f"{state:>5} | {edges:<30} | {self.fail[state]:>4} | {self.output[state]}")  # one row per state


class BreadthFirstSearch(AhoCorasick):  # child class of AhoCorasick that computes failure links
    """Compute failure links and merged outputs level by level."""  # short description of the class

    def __init__(self, automaton):  # constructor receives the parent automaton that was just built
        self.goto = automaton.goto  # share the parent's goto list (same object, not a copy)
        self.fail = automaton.fail  # share the parent's fail list so updates go straight to the parent
        self.output = automaton.output  # share the parent's output list for the same reason
        self.queue = deque()  # FIFO queue of states waiting to be processed

    def run(self):  # perform the breadth-first traversal
        for child in self.goto[0].values():  # every direct child of the root (depth 1)
            self.fail[child] = 0  # depth-1 states always fail back to the root
            self.queue.append(child)  # schedule the child for processing
        while self.queue:  # continue until every state has been processed
            current = self.queue.popleft()  # take the oldest state in the queue (FIFO = breadth-first)
            for char, child in self.goto[current].items():  # look at each outgoing edge of this state
                self.queue.append(child)  # schedule the child so its own children are handled later
                state = self.fail[current]  # start the failure search at the parent's failure state
                while state != 0 and char not in self.goto[state]:  # that state cannot continue with char
                    state = self.fail[state]  # keep falling back toward the root
                self.fail[child] = self.goto[state].get(char, 0)  # set the link, or use root if none fits
                self.output[child].extend(self.output[self.fail[child]])  # inherit patterns from the failure state


class KmerGeneDetector(AhoCorasick):  # child class that searches a genome for all k-mers of one gene
    """Detect a gene in a genome by searching for all of its k-mers at once."""  # short description of the class

    def __init__(self, gene_name, gene_sequence, k):  # constructor receives the gene's name, sequence and k-mer length
        self.gene_name = gene_name  # store the gene name for reports
        self.gene_sequence = gene_sequence  # store the full gene sequence
        self.k = k  # store the k-mer length
        kmers = self.make_kmers()  # cut the gene into overlapping k-mers
        super().__init__(kmers)  # let the parent build the trie and the BFS failure links from the k-mers

    def make_kmers(self):  # cut the gene into every overlapping piece of length k
        kmers = []  # list of k-mers in the order they appear in the gene
        self.offsets = {}  # dictionary: k-mer -> where it first appears in the gene
        for start in range(len(self.gene_sequence) - self.k + 1):  # every possible start position in the gene
            kmer = self.gene_sequence[start:start + self.k]  # take k bases starting here
            if kmer not in self.offsets:  # skip repeats so each k-mer is a pattern only once
                kmers.append(kmer)  # keep the new k-mer
                self.offsets[kmer] = start  # remember where it sits in the gene
        return kmers  # return all unique k-mers

    def find_gene_start(self, summary):  # estimate where the gene starts from the first k-mer that was found
        for kmer in self.patterns:  # k-mers in gene order, so the earliest one found is used
            if summary[kmer]["count"] > 0:  # this k-mer occurs in the genome
                return [position - self.offsets[kmer] for position in summary[kmer]["positions"]]  # step back to the gene start
        return []  # no k-mer was found, so there is no start position

    def screen(self, genome, threshold=0.7):  # search one strand of a genome and decide whether the gene is present
        summary = self.count_matches(genome)  # parent method: counts and positions for every k-mer
        found = [kmer for kmer in self.patterns if summary[kmer]["count"] > 0]  # k-mers seen at least once
        coverage = len(found) / len(self.patterns)  # fraction of the gene's k-mers that were found
        start_positions = self.find_gene_start(summary)  # where the gene starts, even if its first k-mer is mutated
        return {  # return everything in one dictionary
            "gene": self.gene_name,  # name of the gene
            "strand": "+",  # this method only reads the forward strand
            "total_kmers": len(self.patterns),  # how many k-mers the gene has
            "kmers_found": len(found),  # how many of them occur in the genome
            "total_hits": sum(result["count"] for result in summary.values()),  # every match, counting repeats
            "coverage": coverage,  # fraction found, from 0.0 to 1.0
            "detected": coverage >= threshold,  # gene counts as present if coverage reaches the threshold
            "gene_start": start_positions,  # position(s) where the first k-mer was found
            "summary": summary,  # full per-k-mer counts and positions
        }

    def screen_both_strands(self, genome, threshold=0.7):  # search the forward and the reverse strand
        forward = self.screen(genome, threshold)  # screen the forward strand as given
        reverse = self.screen(reverse_complement(genome), threshold)  # screen the other strand of the DNA
        reverse["strand"] = "-"  # mark the result as coming from the reverse strand
        gene_length = len(self.gene_sequence)  # needed to convert reverse-strand positions
        reverse["gene_start"] = [len(genome) - position - gene_length for position in reverse["gene_start"]]  # convert to forward coordinates
        if reverse["coverage"] > forward["coverage"]:  # the gene matches the reverse strand better
            return reverse  # report the reverse-strand result
        return forward  # otherwise report the forward-strand result

    def show_screen(self, genome, label, threshold=0.7, both_strands=False):  # print a short report for one genome
        if both_strands:  # the caller wants both strands searched
            result = self.screen_both_strands(genome, threshold)  # screen both strands
        else:  # the caller wants the forward strand only
            result = self.screen(genome, threshold)  # screen the forward strand
        print(f"genome:       {label}")  # which genome was searched
        print(f"gene:         {result['gene']}  (k = {self.k})")  # gene name and k-mer length
        print(f"k-mers found: {result['kmers_found']} / {result['total_kmers']}")  # match count out of total
        print(f"total hits:   {result['total_hits']}")  # number of matches including repeats
        print(f"coverage:     {result['coverage']:.1%}")  # coverage as a percentage
        print(f"strand:       {result['strand']}")  # which strand gave the result
        print(f"gene start:   {result['gene_start'] if result['gene_start'] else 'not found'}")  # position of the gene start
        print(f"detected:     {'YES' if result['detected'] else 'NO'}")  # final decision
        print()  # blank line after each report
        return result  # return the result for tests and other code


def reverse_complement(sequence):  # return the other strand of the DNA, read in its own 5'->3' direction
    pairs = {"A": "T", "T": "A", "G": "C", "C": "G", "N": "N"}  # each base and the base it pairs with
    return "".join(pairs.get(base, "N") for base in reversed(sequence))  # reverse the order and swap each base


def naive_search(patterns, text):  # brute-force reference implementation used to check the results
    matches = []  # list of (start_index, pattern) tuples
    for pattern in patterns:  # try each pattern separately
        for start in range(len(text) - len(pattern) + 1):  # try every possible start position
            if text[start:start + len(pattern)] == pattern:  # compare the slice with the pattern
                matches.append((start, pattern))  # record the match
    return matches  # return all matches found


def read_patterns(path):  # read a plain text file with one pattern per line
    with open(path) as file:  # open the pattern file for reading
        return [line.strip() for line in file if line.strip()]  # strip whitespace and skip blank lines


def read_sequence(path):  # read one sequence from a plain text file or a single-record FASTA file
    with open(path) as file:  # open the sequence file for reading
        lines = [line.strip() for line in file if not line.startswith(">")]  # drop FASTA header lines
    return "".join(lines).upper()  # join the wrapped lines into one uppercase string


def read_fasta(path):  # read every record in a FASTA file into a dictionary
    records = {}  # dictionary: record name -> sequence
    name = None  # name of the record being read; None until the first header
    with open(path) as file:  # open the FASTA file for reading
        for line in file:  # read the file one line at a time
            line = line.strip()  # remove the newline and surrounding spaces
            if not line:  # skip blank lines
                continue  # go to the next line
            if line.startswith(">"):  # a header line starts a new record
                name = line[1:].split()[0]  # the name is the first word after ">"
                records[name] = []  # start an empty list of sequence lines for it
            else:  # any other line is part of the current sequence
                records[name].append(line.upper())  # keep the line in uppercase
    return {key: "".join(parts) for key, parts in records.items()}  # join each record's lines into one string


def run_textbook_example():  # component 1: the classic example from the original paper
    print("=" * 65)  # section divider
    print("1. Textbook example: he, she, his, hers in 'ushers'")  # section title
    print("=" * 65)  # section divider
    automaton = AhoCorasick(["he", "she", "his", "hers"])  # build the trie and failure links
    automaton.show_automaton()  # print every state with its edges, failure link and output
    print()  # blank line between the two tables
    automaton.show_results("ushers")  # print positions and counts for each pattern
    print()  # blank line after the section


def run_dna_test_data():  # component 2: the small DNA test data files
    print("=" * 65)  # section divider
    print("2. DNA test data")  # section title
    print("=" * 65)  # section divider
    patterns = read_patterns(os.path.join(DATA_FOLDER, "test_patterns.txt"))  # load the patterns
    sequence = read_sequence(os.path.join(DATA_FOLDER, "test_sequence.txt"))  # load the sequence
    print("sequence:", sequence)  # show the sequence
    print()  # blank line before the results table
    automaton = AhoCorasick(patterns)  # build the automaton for the DNA patterns
    automaton.show_results(sequence)  # print positions and counts for each pattern
    same = sorted(automaton.search(sequence)) == sorted(naive_search(patterns, sequence))  # compare with brute force
    print(f"agrees with brute-force search: {same}")  # True means both methods found the same matches
    print()  # blank line after the section


def run_amr_screen(genome_paths, genes_path, k=21):  # component 3: screen genomes for AMR genes
    print("=" * 65)  # section divider
    print("3. AMR gene screen (k-mer search, both strands)")  # section title
    print("=" * 65)  # section divider
    genes = read_fasta(genes_path)  # load every AMR gene pattern
    detectors = [KmerGeneDetector(name, sequence, k) for name, sequence in genes.items()]  # one detector per gene
    for genome_path in genome_paths:  # screen each genome file in turn
        genome = read_sequence(genome_path)  # load the genome as one string
        label = os.path.basename(genome_path)  # use the file name as the label
        print(f"--- {label} ({len(genome):,} bases) ---")  # genome header line
        print(f"{'gene':<6} | {'k-mers found':>13} | {'coverage':>8} | {'strand':>6} | {'start':>10} | detected")  # table header
        for detector in detectors:  # screen this genome for every gene
            result = detector.screen_both_strands(genome)  # search both strands of the genome
            start = result["gene_start"][0] if result["gene_start"] else "-"  # first start position, or a dash
            found = f"{result['kmers_found']}/{result['total_kmers']}"  # k-mers found out of total
            print(f"{result['gene']:<6} | {found:>13} | {result['coverage']:>8.1%} | {result['strand']:>6} | {start:>10} | {'YES' if result['detected'] else 'NO'}")  # one row per gene
        print()  # blank line after each genome


def main():  # run the demo, or screen the files given on the command line
    if len(sys.argv) == 3:  # two arguments: a genome file and a genes file
        run_amr_screen([sys.argv[1]], sys.argv[2])  # screen the user's genome for the user's genes
        return  # nothing else to do
    run_textbook_example()  # component 1
    run_dna_test_data()  # component 2
    genome_paths = [os.path.join(DATA_FOLDER, "s_aureus_simulated_reference.fasta"),  # reference without AMR genes
                    os.path.join(DATA_FOLDER, "s_aureus_simulated_with_amr.fasta")]  # same genome with the AMR genes inserted
    genes_path = os.path.join(DATA_FOLDER, "s_aureus_amr_genes.fasta")  # the three AMR gene patterns
    if all(os.path.exists(path) for path in genome_paths + [genes_path]):  # the simulated data has been generated
        run_amr_screen(genome_paths, genes_path)  # component 3
    else:  # the simulated data is missing
        print("Simulated S. aureus data not found. Run: python prokaryotic_genome_simulator.py")  # tell the user how to make it


if __name__ == "__main__":  # only run the demo when the file is run directly, not when it is imported
    main()  # start the program
