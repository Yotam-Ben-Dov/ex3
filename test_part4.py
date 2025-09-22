#!/usr/bin/env python3

import subprocess
import sys
from collections import defaultdict, Counter
import re
import random

def generate_sentences(grammar_file, num_sentences):
    """Generate sentences using the grammar file."""
    try:
        result = subprocess.run([
            'python3', 'generate.py', grammar_file, '-n', str(num_sentences)
        ], capture_output=True, text=True, timeout=300)
        
        if result.returncode != 0:
            print(f"Error running generate.py: {result.stderr}")
            return []
            
        sentences = [line.strip() for line in result.stdout.split('\n') if line.strip()]
        return sentences
    except subprocess.TimeoutExpired:
        print("Generation timed out!")
        return []
    except Exception as e:
        print(f"Error: {e}")
        return []

def analyze_relative_clauses(sentences):
    """Analyze relative clause constructions in sentences."""
    rel_clause_patterns = []
    rel_sentences = []
    
    for sentence in sentences:
        # Look for relative clause patterns
        # Pattern: NP that VP
        rel_matches = re.findall(r'(\w+(?:\s+\w+)*)\s+that\s+(\w+(?:\s+\w+)*)', sentence)
        if rel_matches:
            rel_sentences.append(sentence)
            rel_clause_patterns.extend(rel_matches)
    
    return rel_sentences, rel_clause_patterns

def analyze_appositives(sentences):
    """Analyze appositive constructions in sentences."""
    app_patterns = []
    app_sentences = []
    
    for sentence in sentences:
        # Look for appositive patterns with commas
        # Pattern: NP , NP
        app_matches = re.findall(r'(\w+(?:\s+\w+)*)\s*,\s*(\w+(?:\s+\w+)*)', sentence)
        if app_matches:
            app_sentences.append(sentence)
            app_patterns.extend(app_matches)
    
    return app_sentences, app_patterns

def test_part4_grammar(grammar_file, num_sentences=100000):
    print("PART 4 GRAMMAR TESTING SUITE")
    print("=" * 70)
    print(f"Testing grammar: {grammar_file}")
    print(f"Extensions: (c) Relative Clauses, (g) Appositives")
    
    # Target sentences for Part 4 features
    target_sentences = {
        # Relative clauses - various complexity levels
        "rel1": "the president that sighed ate a sandwich .",
        "rel2": "the pickle kissed the president that ate the sandwich .",
        "rel3": "the sandwich that the president ate perplexed Sally .",
        "rel4": "Sally wanted the pickle that the president kissed .",
        "rel5": "the president that worked sighed .",
        "rel6": "the president thought that the sandwich that Sally ate sighed .",  # nested
        
        # Appositives - various patterns
        "app1": "Sally , the president , ate a sandwich .",
        "app2": "the president perplexed Sally , the chief of staff .",
        "app3": "the pickle , a delicious sandwich , kissed the floor .",
        "app4": "it perplexed the president , a very fine pickle .",
        "app5": "the sandwich , every delicious pickle , wanted Sally .",
        
        # Combined constructions
        "combo1": "the president that sighed , a very perplexed pickle , ate Sally .",
        "combo2": "Sally , the president that worked , kissed the sandwich .",
    }
    
    print("\nTarget sentences to find:")
    for key, sentence in target_sentences.items():
        if key.startswith("rel"):
            category = "Relative Clause"
        elif key.startswith("app"):
            category = "Appositive"
        else:
            category = "Combined"
        print(f"  ({key}) [{category}] {sentence}")
    
    print(f"\nGenerating {num_sentences:,} sentences...")
    
    sentences = generate_sentences(grammar_file, num_sentences)
    
    if not sentences:
        print("Failed to generate sentences!")
        return
    
    print(f"Successfully generated {len(sentences):,} sentences.")
    
    # Check for target sentences
    found_sentences = {}
    sentence_set = set(sentences)
    
    for key, target in target_sentences.items():
        if target in sentence_set:
            found_sentences[key] = target
    
    print("\n" + "=" * 70)
    print("TARGET SENTENCE RESULTS:")
    print("=" * 70)
    
    rel_found = 0
    app_found = 0
    combo_found = 0
    
    for key, target in target_sentences.items():
        if key.startswith("rel"):
            category = "Relative Clause"
            if key in found_sentences:
                rel_found += 1
        elif key.startswith("app"):
            category = "Appositive"
            if key in found_sentences:
                app_found += 1
        else:
            category = "Combined"
            if key in found_sentences:
                combo_found += 1
        
        if key in found_sentences:
            print(f"✓ ({key}) [{category}] FOUND: {target}")
        else:
            print(f"✗ ({key}) [{category}] NOT FOUND: {target}")
    
    total_found = len(found_sentences)
    total_targets = len(target_sentences)
    
    print(f"\nTARGET SUMMARY:")
    print(f"Relative clauses found: {rel_found}/6")
    print(f"Appositives found: {app_found}/5") 
    print(f"Combined constructions found: {combo_found}/2")
    print(f"Total target sentences found: {total_found}/{total_targets}")
    print(f"Success rate: {(total_found/total_targets)*100:.1f}%")
    
    # Detailed pattern analysis
    print("\n" + "=" * 70)
    print("CONSTRUCTION ANALYSIS:")
    print("=" * 70)
    
    # Analyze relative clauses
    rel_sentences, rel_patterns = analyze_relative_clauses(sentences)
    print(f"\nRelative Clauses:")
    print(f"  Sentences with relative clauses: {len(rel_sentences):,} ({len(rel_sentences)/len(sentences)*100:.2f}%)")
    print(f"  Total relative clause patterns found: {len(rel_patterns):,}")
    
    if rel_patterns:
        # Show most common relative clause patterns
        pattern_counter = Counter(rel_patterns)
        print(f"  Most common patterns:")
        for (antecedent, clause), count in pattern_counter.most_common(5):
            print(f"    '{antecedent}' that '{clause}': {count} times")
    
    # Analyze appositives
    app_sentences, app_patterns = analyze_appositives(sentences)
    print(f"\nAppositives:")
    print(f"  Sentences with appositives: {len(app_sentences):,} ({len(app_sentences)/len(sentences)*100:.2f}%)")
    print(f"  Total appositive patterns found: {len(app_patterns):,}")
    
    if app_patterns:
        # Show most common appositive patterns
        pattern_counter = Counter(app_patterns)
        print(f"  Most common patterns:")
        for (head, appositive), count in pattern_counter.most_common(5):
            print(f"    '{head}' , '{appositive}': {count} times")
    
    # Check for construction complexity
    print(f"\nComplexity Analysis:")
    nested_rel = [s for s in sentences if s.count(" that ") > 1]
    multiple_app = [s for s in sentences if s.count(" , ") > 1]
    combined_constructions = [s for s in sentences if " that " in s and " , " in s]
    
    print(f"  Sentences with nested relative clauses: {len(nested_rel):,}")
    print(f"  Sentences with multiple appositives: {len(multiple_app):,}")
    print(f"  Sentences with both constructions: {len(combined_constructions):,}")
    
    # Grammar coverage check
    print("\n" + "=" * 70)
    print("GRAMMAR COVERAGE CHECK:")
    print("=" * 70)
    
    all_text = " ".join(sentences)
    
    # Check for key components
    coverage_checks = {
        "RelClause rule": " that " in all_text,
        "NP RelClause rule": any(" that " in s for s in sentences),
        "Appositive commas": " , " in all_text,
        "NP , NP rule": any(re.search(r'\w+\s*,\s*\w+', s) for s in sentences),
        "Complex relative clauses": len(nested_rel) > 0,
        "Complex appositives": len(multiple_app) > 0,
        "Combined constructions": len(combined_constructions) > 0,
    }
    
    for check, passed in coverage_checks.items():
        status = "✓" if passed else "✗"
        print(f"  {status} {check}")
    
    # Show example sentences
    print("\n" + "=" * 70)
    print("EXAMPLE SENTENCES:")
    print("=" * 70)
    
    # Relative clause examples
    print("Relative Clause Examples:")
    rel_examples = [s for s in rel_sentences if len(s.split()) < 15]  # shorter examples
    for i, example in enumerate(random.sample(rel_examples, min(5, len(rel_examples))), 1):
        print(f"{i:2d}. {example}")
    
    # Appositive examples
    print("\nAppositive Examples:")
    app_examples = [s for s in app_sentences if len(s.split()) < 15]  # shorter examples
    for i, example in enumerate(random.sample(app_examples, min(5, len(app_examples))), 1):
        print(f"{i:2d}. {example}")
    
    # Complex examples
    if combined_constructions:
        print("\nCombined Construction Examples:")
        for i, example in enumerate(random.sample(combined_constructions, min(3, len(combined_constructions))), 1):
            print(f"{i:2d}. {example}")
    
    # Show some random samples
    print(f"\nRandom Sample (10 sentences):")
    for i, sentence in enumerate(random.sample(sentences, min(10, len(sentences))), 1):
        print(f"{i:2d}. {sentence}")
    
    # Final assessment
    print("\n" + "=" * 70)
    if total_found >= total_targets * 0.8:  # 80% success rate
        print("🎉 EXCELLENT: Most target sentences generated successfully!")
        print("   Part 4 extensions appear to be working well.")
    elif total_found >= total_targets * 0.5:  # 50% success rate
        print("⚠️  GOOD: Many target sentences generated.")
        print("   Consider adjusting weights to improve coverage.")
    else:
        print("❌ NEEDS WORK: Few target sentences generated.")
        print("   Check grammar rules for relative clauses and appositives.")
    
    print(f"Construction coverage: {sum(coverage_checks.values())}/{len(coverage_checks)} checks passed")
    print("=" * 70)

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 test_part4.py <grammar_file> [num_sentences]")
        print("Example: python3 test_part4.py grammar2.txt 50000")
        sys.exit(1)
    
    grammar_file = sys.argv[1]
    num_sentences = int(sys.argv[2]) if len(sys.argv) > 2 else 100000
    
    test_part4_grammar(grammar_file, num_sentences)

if __name__ == "__main__":
    main()