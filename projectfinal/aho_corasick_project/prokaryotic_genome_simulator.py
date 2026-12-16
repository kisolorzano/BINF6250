"""A simple prokaryotic genome simulator that makes test data for the Aho-Corasick AMR screen.

Run it once to create the data files in the data/ folder:
    python prokaryotic_genome_simulator.py

It writes:
  s_aureus_simulated_reference.fasta      simulated genome with the size and GC content of S. aureus NCTC 8325
  s_aureus_simulated_reference_genes.tsv  answer key: every simulated gene in the reference
  s_aureus_amr_genes.fasta                the three AMR gene patterns (mecA, blaZ, ermC)
  s_aureus_simulated_with_amr.fasta       the reference with the three AMR genes inserted
  s_aureus_simulated_with_amr_key.tsv     answer key: where each AMR gene was inserted and how it was changed

IMPORTANT: every sequence here is SIMULATED. The genome and the AMR genes have realistic sizes, GC content
and gene structure (start codon, codons, stop codon) but they are not the real DNA. Replace them with the
real sequences from NCBI or CARD before drawing any biological conclusion.
"""

import os  # used to build file paths and create the data folder
import random  # random number generator; a fixed seed makes every run give the same output


DATA_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")  # folder for the output files

STOP_CODONS = ["TAA", "TAG", "TGA"]  # the three stop codons in the bacterial genetic code
STOP_WEIGHTS = [0.65, 0.12, 0.23]  # AT-rich genomes such as S. aureus use TAA most often

S_AUREUS_PROFILE = {  # genome features of the reference strain S. aureus NCTC 8325 (RefSeq NC_007795.1)
    "name": "S_aureus_NCTC8325_simulated",  # record name used in the FASTA header
    "genome_length": 2821361,  # chromosome length in bases
    "gc_content": 0.329,  # fraction of G and C bases (about 32.9%)
    "coding_density": 0.84,  # fraction of the genome inside genes
    "mean_gene_length": 840,  # average gene length in bases
}

AMR_GENES = [  # three well-known antibiotic resistance genes of S. aureus, with their real lengths
    {"name": "mecA", "length": 2007, "resistance": "methicillin and other beta-lactams (MRSA)", "protein": "PBP2a"},  # penicillin-binding protein 2a
    {"name": "blaZ", "length": 846, "resistance": "penicillin", "protein": "beta-lactamase PC1"},  # enzyme that breaks down penicillin
    {"name": "ermC", "length": 735, "resistance": "erythromycin and other macrolides (MLSB)", "protein": "23S rRNA methyltransferase"},  # changes the drug's target
]

AMR_INSERTIONS = [  # how each AMR gene is placed in the AMR genome (the answer key for the tests)
    {"name": "mecA", "strand": "+", "mutation_rate": 0.0},  # exact copy on the forward strand
    {"name": "blaZ", "strand": "-", "mutation_rate": 0.0},  # exact copy on the reverse strand
    {"name": "ermC", "strand": "+", "mutation_rate": 0.01},  # forward strand with about 1% point mutations
]


class ProkaryoticGenomeSimulator:  # builds a bacterial genome out of simulated genes and gaps between them
    """Simulate a circular bacterial chromosome as one string of genes and intergenic regions."""  # short description

    def __init__(self, name, genome_length, gc_content, coding_density, mean_gene_length, seed):  # store the genome settings
        self.name = name  # record name for the FASTA header
        self.genome_length = genome_length  # target length in bases
        self.gc_content = gc_content  # target fraction of G and C
        self.coding_density = coding_density  # target fraction of bases inside genes
        self.mean_gene_length = mean_gene_length  # average gene length in bases
        self.rng = random.Random(seed)  # private random generator so the seed controls everything
        self.base_weights = [(1 - gc_content) / 2, gc_content / 2, gc_content / 2, (1 - gc_content) / 2]  # weights for A, C, G, T
        self.sense_codons = [a + b + c for a in "ACGT" for b in "ACGT" for c in "ACGT" if a + b + c not in STOP_CODONS]  # the 61 sense codons
        self.codon_weights = self.calibrate_codon_weights()  # codon weights that keep genes at the target GC content
        self.genes = []  # answer key: one dictionary per simulated gene

    def codon_weights_for_gc(self, gc):  # weight of each sense codon if every base is drawn with this GC fraction
        probability = {"A": (1 - gc) / 2, "C": gc / 2, "G": gc / 2, "T": (1 - gc) / 2}  # chance of each base
        return [probability[codon[0]] * probability[codon[1]] * probability[codon[2]] for codon in self.sense_codons]  # product of the three bases

    def sense_codon_gc(self, weights):  # expected GC fraction of codons drawn with these weights
        total = sum(weights)  # weights do not add up to 1 because the stop codons were removed
        gc_bases = sum(weight * (codon.count("G") + codon.count("C")) for codon, weight in zip(self.sense_codons, weights))  # expected G+C per codon
        return gc_bases / total / 3  # divide by the total weight and by 3 bases per codon

    def calibrate_codon_weights(self):  # find codon weights whose expected GC equals the target
        low, high = 0.0, 1.0  # the base-level GC fraction lies somewhere in this range
        for _ in range(50):  # bisection: halve the range 50 times
            middle = (low + high) / 2  # try the middle value
            if self.sense_codon_gc(self.codon_weights_for_gc(middle)) < self.gc_content:  # genes would be too AT-rich
                low = middle  # the answer is higher
            else:  # genes would be too GC-rich
                high = middle  # the answer is lower
        return self.codon_weights_for_gc((low + high) / 2)  # weights for the value that was found

    def random_bases(self, length):  # make random DNA with the genome's GC content
        return "".join(self.rng.choices("ACGT", weights=self.base_weights, k=length))  # draw every base at once

    def random_sense_codons(self, count):  # make codons that are never stop codons
        return "".join(self.rng.choices(self.sense_codons, weights=self.codon_weights, k=count))  # draw them all at once

    def make_gene(self, length):  # make one gene: start codon, sense codons, stop codon
        codon_count = length // 3 - 2  # codons between the start and the stop codon
        middle = self.random_sense_codons(codon_count)  # the body of the gene, with no stop codon inside
        stop = self.rng.choices(STOP_CODONS, weights=STOP_WEIGHTS)[0]  # pick a stop codon
        return "ATG" + middle + stop  # every simulated gene starts with ATG

    def random_gene_length(self):  # pick a gene length that is a multiple of 3
        length = int(self.rng.gammavariate(3.0, self.mean_gene_length / 3.0))  # gamma gives a realistic skewed spread
        length = max(150, min(length, 6000))  # keep genes between 150 and 6,000 bases
        return length - length % 3  # round down to a whole number of codons

    def random_gap_length(self):  # pick the length of an intergenic region
        mean_gap = self.mean_gene_length * (1 - self.coding_density) / self.coding_density  # gap size that gives the target density
        return max(10, int(self.rng.expovariate(1 / mean_gap)))  # exponential spread with at least 10 bases

    def simulate(self):  # build the whole genome
        pieces = []  # list of strings that will be joined into the genome
        position = 0  # current length of the genome being built
        while position < self.genome_length:  # keep adding gap + gene pairs until the target length is reached
            gap = self.random_bases(self.random_gap_length())  # intergenic region before the next gene
            pieces.append(gap)  # add the gap
            position += len(gap)  # move past the gap
            gene = self.make_gene(self.random_gene_length())  # make the next gene
            strand = self.rng.choice(["+", "-"])  # genes sit on either strand
            if position + len(gene) > self.genome_length:  # the gene would run past the end of the genome
                break  # stop adding genes; the tail is filled below
            stored = gene if strand == "+" else reverse_complement(gene)  # reverse-strand genes are stored as their complement
            pieces.append(stored)  # add the gene
            self.genes.append({"id": f"gene_{len(self.genes) + 1:04d}", "start": position, "end": position + len(gene), "strand": strand})  # record it
            position += len(gene)  # move past the gene
        genome = "".join(pieces)[:self.genome_length]  # join the pieces and cut to the exact target length
        genome += self.random_bases(self.genome_length - len(genome))  # fill any remaining bases with intergenic DNA
        return genome  # the finished genome

    def intergenic_positions(self, count):  # pick positions in the middle of gaps, spread across the genome
        gaps = []  # midpoints of the gaps between neighbouring genes
        for left, right in zip(self.genes, self.genes[1:]):  # every pair of neighbouring genes
            if right["start"] - left["end"] >= 20:  # only gaps big enough to insert into cleanly
                gaps.append((left["end"] + right["start"]) // 2)  # the middle of the gap
        step = len(gaps) // (count + 1)  # spacing that spreads the positions evenly
        return [gaps[step * (index + 1)] for index in range(count)]  # one position per insertion


def reverse_complement(sequence):  # return the other strand of the DNA, read in its own 5'->3' direction
    pairs = {"A": "T", "T": "A", "G": "C", "C": "G"}  # each base and the base it pairs with
    return "".join(pairs[base] for base in reversed(sequence))  # reverse the order and swap each base


def mutate(sequence, rate, rng):  # add random point mutations to a sequence
    bases = list(sequence)  # strings cannot be changed, so work on a list
    mutations = []  # list of (offset, old base, new base)
    for offset in range(len(bases)):  # consider every base
        if rng.random() < rate:  # this base mutates with probability equal to the rate
            old = bases[offset]  # the original base
            new = rng.choice([base for base in "ACGT" if base != old])  # pick any different base
            bases[offset] = new  # make the change
            mutations.append((offset, old, new))  # record it for the answer key
    return "".join(bases), mutations  # the mutated sequence and the list of changes


def simulate_amr_genes(seed):  # make the three AMR gene patterns
    genes = {}  # dictionary: gene name -> sequence
    for info in AMR_GENES:  # one gene at a time
        gene_seed = f"amr-{info['name']}-{seed}"  # own text seed per gene, so no gene shares the genome's random numbers
        maker = ProkaryoticGenomeSimulator(info["name"], 0, S_AUREUS_PROFILE["gc_content"], 1.0, 1, gene_seed)  # gene maker
        genes[info["name"]] = maker.make_gene(info["length"])  # gene with the real gene's length
    return genes  # all three genes


def insert_amr_genes(genome, positions, amr_genes, seed):  # put the AMR genes into a copy of the genome
    rng = random.Random(seed)  # random generator for the mutations
    plan = []  # list of (position, insertion settings, sequence to insert, mutations)
    for position, settings in zip(positions, AMR_INSERTIONS):  # pair each position with a gene
        sequence, mutations = mutate(amr_genes[settings["name"]], settings["mutation_rate"], rng)  # apply any mutations
        stored = sequence if settings["strand"] == "+" else reverse_complement(sequence)  # reverse-strand genes are stored complemented
        plan.append((position, settings, stored, mutations))  # remember everything needed to insert it
    plan.sort(key=lambda item: item[0])  # insert from the start of the genome to the end
    pieces = []  # pieces of the new genome
    previous = 0  # end of the last piece of original genome that was copied
    shift = 0  # how many bases have been inserted so far
    key = []  # answer key rows
    for position, settings, stored, mutations in plan:  # one insertion at a time
        pieces.append(genome[previous:position])  # copy the original genome up to the insertion point
        pieces.append(stored)  # insert the gene
        start = position + shift  # where the gene starts in the new genome
        key.append({"gene": settings["name"], "start": start, "end": start + len(stored), "strand": settings["strand"],  # location
                    "length": len(stored), "mutation_rate": settings["mutation_rate"], "mutations": mutations})  # changes
        shift += len(stored)  # later positions move right by the gene's length
        previous = position  # continue copying from the insertion point
    pieces.append(genome[previous:])  # copy the rest of the genome
    return "".join(pieces), key  # the new genome and its answer key


def write_fasta(path, records, line_width=60):  # write one or more sequences in FASTA format
    with open(path, "w") as file:  # open the file for writing
        for header, sequence in records:  # one record at a time
            file.write(f">{header}\n")  # header line
            for start in range(0, len(sequence), line_width):  # wrap the sequence
                file.write(sequence[start:start + line_width] + "\n")  # one line of bases


def gc_fraction(sequence):  # fraction of G and C in a sequence
    return (sequence.count("G") + sequence.count("C")) / len(sequence)  # count G and C and divide by the length


def build_s_aureus_data(folder=DATA_FOLDER, seed=8325):  # make every S. aureus data file
    os.makedirs(folder, exist_ok=True)  # create the data folder if needed
    simulator = ProkaryoticGenomeSimulator(seed=seed, **S_AUREUS_PROFILE)  # simulator with the S. aureus settings
    reference = simulator.simulate()  # simulate the reference genome
    write_fasta(os.path.join(folder, "s_aureus_simulated_reference.fasta"),  # reference genome file
                [(f"{simulator.name} SIMULATED reference, {len(reference)} bp, GC {gc_fraction(reference):.3f}, seed {seed}", reference)])  # header and sequence
    with open(os.path.join(folder, "s_aureus_simulated_reference_genes.tsv"), "w") as file:  # answer key for the reference genes
        file.write("id\tstart\tend\tstrand\n")  # column names (start is 0-based, end is exclusive)
        for gene in simulator.genes:  # one row per gene
            file.write(f"{gene['id']}\t{gene['start']}\t{gene['end']}\t{gene['strand']}\n")  # write the row

    amr_genes = simulate_amr_genes(seed)  # make the three AMR gene patterns
    records = []  # FASTA records for the genes file
    for info in AMR_GENES:  # keep the order of the gene table
        header = f"{info['name']} SIMULATED {info['protein']}; resistance to {info['resistance']}; {info['length']} bp"  # describe the gene
        records.append((header, amr_genes[info["name"]]))  # add the record
    write_fasta(os.path.join(folder, "s_aureus_amr_genes.fasta"), records)  # write the genes file

    positions = simulator.intergenic_positions(len(AMR_INSERTIONS))  # pick gaps to insert into
    with_amr, key = insert_amr_genes(reference, positions, amr_genes, seed)  # insert the genes
    write_fasta(os.path.join(folder, "s_aureus_simulated_with_amr.fasta"),  # AMR genome file
                [(f"{simulator.name}_with_AMR SIMULATED, reference plus mecA, blaZ, ermC, {len(with_amr)} bp", with_amr)])  # header and sequence
    with open(os.path.join(folder, "s_aureus_simulated_with_amr_key.tsv"), "w") as file:  # answer key for the AMR genome
        file.write("gene\tstart\tend\tstrand\tlength\tmutation_rate\tmutations\n")  # column names (start is 0-based, end is exclusive)
        for row in key:  # one row per inserted gene
            changes = ",".join(f"{offset}:{old}>{new}" for offset, old, new in row["mutations"]) or "none"  # offsets within the gene
            file.write(f"{row['gene']}\t{row['start']}\t{row['end']}\t{row['strand']}\t{row['length']}\t{row['mutation_rate']}\t{changes}\n")  # write the row
    return reference, simulator.genes, amr_genes, with_amr, key  # return everything for tests and reports


def main():  # build the data and print a short summary
    reference, genes, amr_genes, with_amr, key = build_s_aureus_data()  # make every file
    coding = sum(gene["end"] - gene["start"] for gene in genes) / len(reference)  # fraction of the genome in genes
    print(f"reference genome: {len(reference):,} bp, GC {gc_fraction(reference):.1%}, {len(genes):,} genes, coding density {coding:.1%}")  # reference summary
    for name, sequence in amr_genes.items():  # one line per AMR gene
        print(f"AMR gene {name}: {len(sequence):,} bp, GC {gc_fraction(sequence):.1%}")  # gene summary
    print(f"AMR genome: {len(with_amr):,} bp")  # AMR genome summary
    for row in key:  # where each gene was inserted
        print(f"  {row['gene']} at {row['start']:,}-{row['end']:,} ({row['strand']} strand), {len(row['mutations'])} point mutations")  # insertion summary
    print(f"files written to {DATA_FOLDER}")  # where to find the files


if __name__ == "__main__":  # only build the data when the file is run directly
    main()  # start the program
