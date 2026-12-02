# Implementation Progress Report

## Project Snapshot
A short recap of:
**Research question**: How does the Aho-Corasick algorithm detect antibiotic resistant genes in bacteria? 
**Algorithm**: Aho-Corasick, combinatorial algorithm (similar to Burrows-WHeeler Transform)
**Current implementation status**: I have created the necessary code used for implementation on the toy dataset. I am in progress of working on scalability to use larger datasets, such as FASTA files or a synthetic dataset. 

## What Is Implemented

**Fully Implemented**
* Basic implementation of the code
  * method: ```build_trie```, ```build_failure_links```

**Partially Implemented**
* Validation Tests
* Formatting - including doc-strings and comments

**Still Missing**
* Using ```if __name___ = "__main__":
* Scalability
* An Output file

**Deviations**
* Structural Decisions
  * Added more attributes:
    * Reasoning: After reviewing additional resources and starting the codes, more attributes were required for the code than the initially proposed ones. Each contain purpose to storing large amounts of data at the beginning and as the methods modify the existing stored data. 
  * Added more methods: 
    * Reasoning: A rule that has been engraved in my mind from this class is that "a function should perform one thing." When writing the code, I noticed that some larger steps could be broken into smaller methods. Additionally, I wanted to include formatting of the output to present an organized output with a visualization of the algorithm. 
  * Embedded method ```build_output_links``` into existing methods:
    * Reasoning: The storing of output (or suffix) links can be complicated. With the help of Claude, I was able to simplify this step to displaying the output. This is stored as an attribute in ```self.output[current].append(pattern)  # the last state reached marks the end of this pattern``` as well as in the ```BFS``` class as
    
      ```
  self.fail[child] = self.goto[state].get(char, 0)  # set the link, or use root if none fits
  self.output[child].extend(self.output[self.fail[child]])  # inherit patterns from the failure state
      ```
    
  * Altered methods (e.g. ```build_automaton``` turned into ```search```):
    * Reasoning: This follows the same reasoning as to why I added more methods. Building the automaton for the Aho-Corasick algorithm can be difficult so I broke it into smaller methods with distinguishable steps.
  * Added a child class for the Breadth First Search algorithm
    * Reasoning: I wanted to create an additional class that is separate from the Aho-Corasick algorithm to display that this relies on an alternate algorithm. A question here that I have is if this was the correct implementation or if I should have this as a separate Python script. 
* Format of Outputs
  * Reasoning: To visualize the outputs and distinguish the different outputs. From some feedback that I received on the Concept.md was to include the index positions and the match counts as the output. I additionally wanted to include the failure links and output links to distinguish the two concepts. 


## Prototype Demo Description

“Prototype Run”:
1. Open the Jupyter Notebook labeled: aho_corasick.ipynb
2. Download the test_patterns.txt and test_sequence.txt - the code will expect two data files, one for the sequence(s) and one for the pattern(s)
3. Run the code one block at a time, including the tests for validation. 
4. View the outputs - they will be located below each of the code blocks in text or formatted to simulate a table.

Example: 
The following images represent one of the tests in the code. A common example that was used throughout the resources was the word "ushers".

<img width="1050" height="677" alt="Screenshot 2026-12-01 at 11 01 42 PM" src="https://github.com/user-attachments/assets/e2cfb71d-30d1-4a43-9a71-394a1ba3ebc8" />

The first output is a table that displays the state (the number of nodes within the trie), the go-to edges (the branches of the trie), fail (the generated fail links) and the output (the results of the patterns found in the sequence).

<img width="398" height="204" alt="Screenshot 2026-12-01 at 11 01 53 PM" src="https://github.com/user-attachments/assets/68bab054-a353-45e7-a110-7911d511a163" />

The second output is another table that contains the pattern searched for, the position index found and the number of times the pattern appeared in the sequence. 

To view a live demonstration of what the code is doing visit the following link: https://kenneth-ye.github.io/AhoCorasick-Algorithm-Visualizer/ 

## Data Documentation

**Nature and Origin of Test Data:** 

*Section 4: Test with "ushers"*
* The data originates from various resources I have read when providing an example of the algorithm. I wanted to validate my code by using a common example. 

*Section 5: Test with sequence*
* The data originates from a random data generator to ensure that the code works with sequences. 

**Preprocessing Steps**
* No preprocessing steps at the current moment. There may be some filtering or sampling as I scale to larger datasets.

**"Ground Truth"**
* I am interpreting the results as is, with the validation of the Visualizer provided as a link above. 

## Initial Observations

The Aho-Corasick algorithm is behaving with the simple tests provided in the code. The code has run fast and there has not been any unusual or unexpected outputs. As mentioned previously, I have been comparing my results with the visualizer above provided by another GitHub user. 


## Reflection on Changes and Challenges
The implementation diverged from the original plan in various steps, such as the inclusion on additional elements and modifying existing elements from the pseudocode. Each were necessary to produce the output I desired and provide a maleable code that can be used for increasing scaleability. Starting the code was my biggest challenge because with the lecture section of class, we have the input of other peers to collaborate with; however this project I am on my own. This was a daunting experience. 

The design challenges and constructing the code was my biggest obstacle and is my biggest obstacle to face. Designing code from scratch is a difficult task on its own as I can explain to an individual what the algorithm entails, its taking the time to sit and construct the code that was challenging. The recent project with Hidden Markov Models was useful as it provided additional guidance with how to start the code, how to use object-oriented programming and design a notebook from scratch. 

To make the project manageable, I decided to keep the code simple to concepts that I already know and introduce only one or two new concepts (e.g. the use of queues). Based on the code I have so far, I am celebrating the tiny victory. I believe that greater challenges lie ahead when I start to use larger datasets. There are some components I may have to scale down on due to memory limitations. 

## Next Steps

* Increase testing and validation
* Attempt to increase scalability
* Provide a more detailed and cohesive background
* Review the Partially Implemented and Missing Implementation sections

## Generative AI Disclosure (If Used)
Anthropic. (2026). Claude (Opus 5.5) [Large language model]. https://claude.ai

Use: For understanding the code, specifically output (suffix links) implementation and how to best utilize object-oriented programming. 
Justification: I wanted to practice object-oriented programming because of its versatile use. Claude helped me explain some key features and the best methods to implement it. 
