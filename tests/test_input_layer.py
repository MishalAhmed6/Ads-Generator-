"""
Unit tests for the Input Layer module.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from input_layer import InputLayer, InputData, InputType, ProcessingStatus
from input_layer.exceptions import InputLayerError, ValidationError, ProcessingError


class TestInputLayer(unittest.TestCase):
    """Test cases for InputLayer class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.input_layer = InputLayer()
    
    def test_process_competitor_name(self):
        """Test competitor name processing."""
        result = self.input_layer.process_single("apple inc.", InputType.COMPETITOR_NAME)
        self.assertEqual(result.processed_data, "Apple Inc.")
        self.assertTrue(result.validation_result.is_valid)
    
    def test_process_hashtag(self):
        """Test hashtag processing."""
        result = self.input_layer.process_single("#marketing #digital", InputType.HASHTAG)
        self.assertTrue("#Marketing" in result.processed_data)
        self.assertTrue(result.validation_result.is_valid)
    
    def test_process_zipcode(self):
        """Test ZIP code processing."""
        result = self.input_layer.process_single("12345-6789", InputType.ZIP_CODE)
        self.assertEqual(result.processed_data, "12345-6789")
        self.assertTrue(result.validation_result.is_valid)
    
    def test_batch_processing(self):
        """Test batch processing."""
        data = ["apple inc.", "microsoft corp"]
        results = self.input_layer.process_batch(data, InputType.COMPETITOR_NAME)
        self.assertEqual(len(results), 2)
        self.assertEqual(results[0].processed_data, "Apple Inc.")
    
    def test_validation_only(self):
        """Test validation without processing."""
        validation = self.input_layer.validate_single("", InputType.COMPETITOR_NAME)
        self.assertFalse(validation["is_valid"])
        self.assertTrue(len(validation["errors"]) > 0)
    
    def test_statistics(self):
        """Test statistics tracking."""
        self.input_layer.process_single("test", InputType.COMPETITOR_NAME)
        stats = self.input_layer.get_statistics()
        self.assertEqual(stats["statistics"]["total_processed"], 1)


if __name__ == "__main__":
    unittest.main()
