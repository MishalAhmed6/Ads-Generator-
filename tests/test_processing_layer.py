"""
Unit tests for the Processing Layer module.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from processing_layer import ProcessingLayer, ToneAnalyzer, KeywordExtractor, RegionalAnalyzer
from processing_layer.models.context_types import ToneType, SentimentType, KeywordCategory, RegionType


class TestProcessingLayer(unittest.TestCase):
    """Test cases for ProcessingLayer class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.processing_layer = ProcessingLayer()
        self.sample_data = [
            {
                "input_type": "competitor_name",
                "processed_data": "Local Family Bakery",
                "validation_result": {"is_valid": True}
            },
            {
                "input_type": "hashtag",
                "processed_data": "#local #fresh #handmade",
                "validation_result": {"is_valid": True}
            },
            {
                "input_type": "zip_code",
                "processed_data": "10001",
                "validation_result": {"is_valid": True}
            }
        ]
    
    def test_build_context(self):
        """Test building complete marketing context."""
        context = self.processing_layer.build_context(self.sample_data)
        
        self.assertIsNotNone(context.tone_analysis)
        self.assertIsNotNone(context.keyword_patterns)
        self.assertIsNotNone(context.regional_info)
        self.assertGreaterEqual(context.confidence_score, 0.0)
        self.assertLessEqual(context.confidence_score, 1.0)
    
    def test_tone_analysis_only(self):
        """Test tone analysis only."""
        tone_analysis = self.processing_layer.analyze_tone_only(self.sample_data)
        
        self.assertIsInstance(tone_analysis.primary_tone, ToneType)
        self.assertIsInstance(tone_analysis.sentiment, SentimentType)
        self.assertGreaterEqual(tone_analysis.confidence, 0.0)
        self.assertLessEqual(tone_analysis.confidence, 1.0)
    
    def test_keyword_extraction_only(self):
        """Test keyword extraction only."""
        keyword_patterns = self.processing_layer.extract_keywords_only(self.sample_data)
        
        self.assertIsInstance(keyword_patterns.industry_keywords, list)
        self.assertIsInstance(keyword_patterns.technology_keywords, list)
        self.assertIsInstance(keyword_patterns.frequency_map, dict)
    
    def test_regional_analysis_only(self):
        """Test regional analysis only."""
        regional_info = self.processing_layer.analyze_regional_only(self.sample_data)
        
        self.assertIsNotNone(regional_info.zip_codes_analyzed)
        self.assertIn("10001", regional_info.zip_codes_analyzed)
    
    def test_statistics(self):
        """Test statistics tracking."""
        self.processing_layer.build_context(self.sample_data)
        stats = self.processing_layer.get_statistics()
        
        self.assertEqual(stats["statistics"]["total_processed"], 1)
        self.assertEqual(stats["statistics"]["successful"], 1)
    
    def test_export_context(self):
        """Test context export functionality."""
        context = self.processing_layer.build_context(self.sample_data)
        
        json_export = self.processing_layer.export_context(context, "json")
        self.assertIsInstance(json_export, str)
        self.assertIn("tone_analysis", json_export)
        
        summary_export = self.processing_layer.export_context(context, "summary")
        self.assertIsInstance(summary_export, str)
        self.assertIn("Marketing Context Analysis Report", summary_export)


class TestToneAnalyzer(unittest.TestCase):
    """Test cases for ToneAnalyzer class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.tone_analyzer = ToneAnalyzer()
        self.sample_data = [
            {
                "input_type": "competitor_name",
                "processed_data": "Local Family Bakery"
            },
            {
                "input_type": "hashtag",
                "processed_data": "#local #fresh #community"
            }
        ]
    
    def test_analyze_local_tone(self):
        """Test analysis of local business tone."""
        tone_analysis = self.tone_analyzer.analyze(self.sample_data)
        
        self.assertEqual(tone_analysis.primary_tone, ToneType.LOCAL)
        self.assertGreater(len(tone_analysis.local_indicators), 0)
    
    def test_analyze_corporate_tone(self):
        """Test analysis of corporate business tone."""
        corporate_data = [
            {
                "input_type": "competitor_name",
                "processed_data": "Microsoft Corporation"
            },
            {
                "input_type": "hashtag",
                "processed_data": "#enterprise #software #solutions"
            }
        ]
        
        tone_analysis = self.tone_analyzer.analyze(corporate_data)
        
        self.assertEqual(tone_analysis.primary_tone, ToneType.CORPORATE)
        self.assertGreater(len(tone_analysis.corporate_indicators), 0)


class TestKeywordExtractor(unittest.TestCase):
    """Test cases for KeywordExtractor class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.keyword_extractor = KeywordExtractor()
        self.sample_data = [
            {
                "input_type": "competitor_name",
                "processed_data": "Tech Solutions Inc."
            },
            {
                "input_type": "hashtag",
                "processed_data": "#technology #software #innovation"
            }
        ]
    
    def test_extract_keywords(self):
        """Test keyword extraction."""
        keyword_patterns = self.keyword_extractor.analyze(self.sample_data)
        
        self.assertGreater(len(keyword_patterns.technology_keywords), 0)
        self.assertGreater(len(keyword_patterns.frequency_map), 0)
    
    def test_categorize_keywords(self):
        """Test keyword categorization."""
        keyword_patterns = self.keyword_extractor.analyze(self.sample_data)
        
        # Test getting all keywords
        all_keywords = keyword_patterns.get_all_keywords()
        self.assertIsInstance(all_keywords, list)
        
        # Test getting category keywords
        tech_keywords = keyword_patterns.get_category_keywords(KeywordCategory.TECHNOLOGY)
        self.assertIsInstance(tech_keywords, list)


class TestRegionalAnalyzer(unittest.TestCase):
    """Test cases for RegionalAnalyzer class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.regional_analyzer = RegionalAnalyzer()
        self.sample_data = [
            {
                "input_type": "zip_code",
                "processed_data": "10001"
            },
            {
                "input_type": "zip_code",
                "processed_data": "90210"
            }
        ]
    
    def test_analyze_regions(self):
        """Test regional analysis."""
        regional_info = self.regional_analyzer.analyze(self.sample_data)
        
        self.assertIsNotNone(regional_info.primary_region)
        self.assertIsInstance(regional_info.zip_codes_analyzed, list)
        self.assertIn("10001", regional_info.zip_codes_analyzed)
    
    def test_extract_five_digit_zip(self):
        """Test ZIP code extraction."""
        # Test various ZIP formats
        test_cases = [
            ("12345", "12345"),
            ("12345-6789", "12345"),
            ("12345 6789", "12345"),
            ("123456789", "12345")
        ]
        
        for input_zip, expected in test_cases:
            result = self.regional_analyzer._extract_five_digit_zip(input_zip)
            self.assertEqual(result, expected)


if __name__ == "__main__":
    unittest.main()
