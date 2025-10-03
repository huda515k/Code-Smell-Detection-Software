"""
Code Smell Detection Application
Detects six common code smells in Python source code.
"""

import ast
import re
import argparse
import yaml
import sys
from pathlib import Path
from typing import List, Dict, Any, Set, Tuple
from difflib import SequenceMatcher
from dataclasses import dataclass


@dataclass
class SmellResult:
    """Represents a detected code smell."""
    smell_type: str
    file_path: str
    start_line: int
    end_line: int
    description: str
    severity: str = "medium"


class CodeSmellDetector:
    """Main class for detecting code smells in Python files."""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config = self._load_config(config_path)
        self.active_smells = set()
        self.results = []
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        try:
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            # Default configuration if file not found
            return {
                'smells': {
                    'LongMethod': {'enabled': True, 'threshold': 30},
                    'GodClass': {'enabled': True, 'method_threshold': 10, 'line_threshold': 200},
                    'DuplicatedCode': {'enabled': True, 'min_block_size': 5, 'similarity_threshold': 0.8},
                    'LargeParameterList': {'enabled': True, 'threshold': 5},
                    'MagicNumbers': {'enabled': True, 'ignore_common': True},
                    'FeatureEnvy': {'enabled': True, 'external_call_threshold': 3}
                }
            }
    
    def configure_smells(self, only_smells: List[str] = None, exclude_smells: List[str] = None):
        """Configure which smells to detect based on CLI arguments."""
        if only_smells:
            self.active_smells = set(only_smells)
        elif exclude_smells:
            all_smells = set(self.config['smells'].keys())
            self.active_smells = all_smells - set(exclude_smells)
        else:
            # Use configuration file settings
            self.active_smells = {
                smell for smell, config in self.config['smells'].items()
                if config.get('enabled', True)
            }
    
    def analyze_file(self, file_path: str) -> List[SmellResult]:
        """Analyze a single Python file for code smells."""
        self.results = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                source_code = f.read()
                
            tree = ast.parse(source_code)
            lines = source_code.split('\n')
            
            # Run enabled smell detectors
            if 'LongMethod' in self.active_smells:
                self._detect_long_methods(tree, file_path)
            
            if 'GodClass' in self.active_smells:
                self._detect_god_classes(tree, file_path, lines)
            
            if 'DuplicatedCode' in self.active_smells:
                self._detect_duplicated_code(lines, file_path)
            
            if 'LargeParameterList' in self.active_smells:
                self._detect_large_parameter_lists(tree, file_path)
            
            if 'MagicNumbers' in self.active_smells:
                self._detect_magic_numbers(tree, file_path)
            
            if 'FeatureEnvy' in self.active_smells:
                self._detect_feature_envy(tree, file_path)
                
        except Exception as e:
            print(f"Error analyzing {file_path}: {e}")
        
        return self.results
    
    def _detect_long_methods(self, tree: ast.AST, file_path: str):
        """Detect methods that are too long."""
        threshold = self.config['smells']['LongMethod']['threshold']
        
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                method_lines = node.end_lineno - node.lineno + 1
                if method_lines > threshold:
                    self.results.append(SmellResult(
                        smell_type="Long Method",
                        file_path=file_path,
                        start_line=node.lineno,
                        end_line=node.end_lineno,
                        description=f"Method '{node.name}' has {method_lines} lines (threshold: {threshold})",
                        severity="high" if method_lines > threshold * 2 else "medium"
                    ))
    
    def _detect_god_classes(self, tree: ast.AST, file_path: str, lines: List[str]):
        """Detect classes that are too large (God Classes/Blob)."""
        method_threshold = self.config['smells']['GodClass']['method_threshold']
        line_threshold = self.config['smells']['GodClass']['line_threshold']
        
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                # Count methods
                methods = [n for n in node.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
                method_count = len(methods)
                
                # Count lines
                class_lines = node.end_lineno - node.lineno + 1
                
                if method_count > method_threshold or class_lines > line_threshold:
                    description = f"Class '{node.name}' has {method_count} methods and {class_lines} lines "
                    description += f"(thresholds: {method_threshold} methods, {line_threshold} lines)"
                    
                    self.results.append(SmellResult(
                        smell_type="God Class",
                        file_path=file_path,
                        start_line=node.lineno,
                        end_line=node.end_lineno,
                        description=description,
                        severity="high"
                    ))
    
    def _detect_duplicated_code(self, lines: List[str], file_path: str):
        """Detect duplicated code blocks."""
        min_block_size = self.config['smells']['DuplicatedCode']['min_block_size']
        similarity_threshold = self.config['smells']['DuplicatedCode']['similarity_threshold']
        
        # Normalize lines (remove whitespace and comments for comparison)
        normalized_lines = []
        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped and not stripped.startswith('#'):
                normalized_lines.append((i + 1, stripped))
        
        # Find duplicated blocks
        found_duplicates = set()
        
        for i in range(len(normalized_lines) - min_block_size + 1):
            for j in range(i + min_block_size, len(normalized_lines) - min_block_size + 1):
                block1 = [line[1] for line in normalized_lines[i:i + min_block_size]]
                block2 = [line[1] for line in normalized_lines[j:j + min_block_size]]
                
                similarity = SequenceMatcher(None, block1, block2).ratio()
                
                if similarity >= similarity_threshold:
                    start1 = normalized_lines[i][0]
                    start2 = normalized_lines[j][0]
                    
                    # Avoid reporting the same duplication multiple times
                    dup_key = tuple(sorted([start1, start2]))
                    if dup_key not in found_duplicates:
                        found_duplicates.add(dup_key)
                        
                        self.results.append(SmellResult(
                            smell_type="Duplicated Code",
                            file_path=file_path,
                            start_line=start1,
                            end_line=start1 + min_block_size - 1,
                            description=f"Duplicated code block (lines {start1}-{start1 + min_block_size - 1} similar to {start2}-{start2 + min_block_size - 1}, similarity: {similarity:.1%})",
                            severity="medium"
                        ))
    
    def _detect_large_parameter_lists(self, tree: ast.AST, file_path: str):
        """Detect methods with too many parameters."""
        threshold = self.config['smells']['LargeParameterList']['threshold']
        
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                param_count = len(node.args.args)
                if node.args.vararg:
                    param_count += 1
                if node.args.kwarg:
                    param_count += 1
                
                if param_count > threshold:
                    self.results.append(SmellResult(
                        smell_type="Large Parameter List",
                        file_path=file_path,
                        start_line=node.lineno,
                        end_line=node.lineno,
                        description=f"Method '{node.name}' has {param_count} parameters (threshold: {threshold})",
                        severity="medium"
                    ))
    
    def _detect_magic_numbers(self, tree: ast.AST, file_path: str):
        """Detect magic numbers in the code."""
        ignore_common = self.config['smells']['MagicNumbers']['ignore_common']
        common_numbers = {0, 1, -1, 2} if ignore_common else set()
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
                if node.value not in common_numbers:
                    # Skip if it's in a constant assignment
                    parent = getattr(node, 'parent', None)
                    if isinstance(parent, ast.Assign):
                        targets = parent.targets
                        if any(isinstance(t, ast.Name) and t.id.isupper() for t in targets):
                            continue
                    
                    self.results.append(SmellResult(
                        smell_type="Magic Number",
                        file_path=file_path,
                        start_line=node.lineno,
                        end_line=node.lineno,
                        description=f"Magic number '{node.value}' found (consider using a named constant)",
                        severity="low"
                    ))
    
    def _detect_feature_envy(self, tree: ast.AST, file_path: str):
        """Detect methods that use other classes more than their own."""
        threshold = self.config['smells']['FeatureEnvy']['external_call_threshold']
        
        for class_node in ast.walk(tree):
            if isinstance(class_node, ast.ClassDef):
                for method_node in class_node.body:
                    if isinstance(method_node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        external_calls = 0
                        
                        for node in ast.walk(method_node):
                            if isinstance(node, ast.Attribute):
                                # Count attribute accesses on parameters or other objects
                                if isinstance(node.value, ast.Name):
                                    # Check if it's accessing attributes of parameters
                                    param_names = [arg.arg for arg in method_node.args.args[1:]]  # Skip 'self'
                                    if node.value.id in param_names:
                                        external_calls += 1
                        
                        if external_calls > threshold:
                            self.results.append(SmellResult(
                                smell_type="Feature Envy",
                                file_path=file_path,
                                start_line=method_node.lineno,
                                end_line=method_node.end_lineno,
                                description=f"Method '{method_node.name}' has {external_calls} external attribute accesses (threshold: {threshold})",
                                severity="medium"
                            ))
    
    def generate_report(self, results: List[SmellResult]) -> str:
        """Generate a formatted report of detected smells."""
        if not results:
            return f"No code smells detected.\nActive detectors: {', '.join(sorted(self.active_smells))}"
        
        # Group results by smell type
        grouped_results = {}
        for result in results:
            if result.smell_type not in grouped_results:
                grouped_results[result.smell_type] = []
            grouped_results[result.smell_type].append(result)
        
        report_lines = [
            "=" * 60,
            "CODE SMELL DETECTION REPORT",
            "=" * 60,
            f"Active detectors: {', '.join(sorted(self.active_smells))}",
            f"Total smells found: {len(results)}",
            ""
        ]
        
        for smell_type, smell_results in grouped_results.items():
            report_lines.append(f"{smell_type.upper()} ({len(smell_results)} found)")
            report_lines.append("-" * 40)
            
            for result in smell_results:
                report_lines.append(f"  File: {result.file_path}")
                report_lines.append(f"  Lines: {result.start_line}-{result.end_line}")
                report_lines.append(f"  Severity: {result.severity}")
                report_lines.append(f"  Description: {result.description}")
                report_lines.append("")
        
        return "\n".join(report_lines)


def main():
    """Main function to run the code smell detector."""
    parser = argparse.ArgumentParser(description="Detect code smells in Python files")
    parser.add_argument("files", nargs="+", help="Python files to analyze")
    parser.add_argument("--config", default="config.yaml", help="Configuration file path")
    parser.add_argument("--only", help="Only run these detectors (comma-separated)")
    parser.add_argument("--exclude", help="Exclude these detectors (comma-separated)")
    parser.add_argument("--output", help="Output file for the report")
    
    args = parser.parse_args()
    
    # Initialize detector
    detector = CodeSmellDetector(args.config)
    
    # Configure active smells
    only_smells = args.only.split(',') if args.only else None
    exclude_smells = args.exclude.split(',') if args.exclude else None
    detector.configure_smells(only_smells, exclude_smells)
    
    # Analyze files
    all_results = []
    for file_path in args.files:
        if Path(file_path).exists():
            results = detector.analyze_file(file_path)
            all_results.extend(results)
        else:
            print(f"Warning: File {file_path} not found")
    
    # Generate report
    report = detector.generate_report(all_results)
    
    # Output report
    if args.output:
        with open(args.output, 'w') as f:
            f.write(report)
        print(f"Report saved to {args.output}")
    else:
        print(report)


# Add parent references for better AST analysis
class ParentNodeVisitor(ast.NodeVisitor):
    """Visitor to add parent references to AST nodes."""
    
    def visit(self, node):
        for child in ast.iter_child_nodes(node):
            child.parent = node
        self.generic_visit(node)


def add_parent_references(tree):
    """Add parent references to all nodes in the AST."""
    visitor = ParentNodeVisitor()
    visitor.visit(tree)
    return tree


# Patch the analyze_file method to add parent references
original_analyze_file = CodeSmellDetector.analyze_file

def patched_analyze_file(self, file_path: str) -> List[SmellResult]:
    """Patched version that adds parent references."""
    self.results = []
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            source_code = f.read()
            
        tree = ast.parse(source_code)
        tree = add_parent_references(tree)  # Add parent references
        lines = source_code.split('\n')
        
        # Run enabled smell detectors
        if 'LongMethod' in self.active_smells:
            self._detect_long_methods(tree, file_path)
        
        if 'GodClass' in self.active_smells:
            self._detect_god_classes(tree, file_path, lines)
        
        if 'DuplicatedCode' in self.active_smells:
            self._detect_duplicated_code(lines, file_path)
        
        if 'LargeParameterList' in self.active_smells:
            self._detect_large_parameter_lists(tree, file_path)
        
        if 'MagicNumbers' in self.active_smells:
            self._detect_magic_numbers(tree, file_path)
        
        if 'FeatureEnvy' in self.active_smells:
            self._detect_feature_envy(tree, file_path)
            
    except Exception as e:
        print(f"Error analyzing {file_path}: {e}")
    
    return self.results

# Replace the method
CodeSmellDetector.analyze_file = patched_analyze_file


if __name__ == "__main__":
    main()