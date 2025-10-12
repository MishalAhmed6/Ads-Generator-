"""
Unit tests for the AI Generation Layer module.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest
from unittest.mock import Mock, patch
from ai_generation_layer import AIGenerationLayer, GeminiProvider
from ai_generation_layer.models.content_types import ContentType, ContentStatus
from ai_generation_layer.exceptions import AIGenerationError, ProviderError


class TestAIGenerationLayer(unittest.TestCase):
    """Test cases for AIGenerationLayer class."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Mock the provider to avoid needing actual API key
        self.mock_provider = Mock(spec=GeminiProvider)
        self.mock_provider.generate_content.return_value = "Test content"
        self.mock_provider.get_model_info.return_value = {
            "provider": "gemini",
            "model_name": "gemini-1.5-flash",
            "available": True
        }
        
        # Create AI generator with mocked provider
        with patch('ai_generation_layer.core.ai_generation_layer.GeminiProvider', return_value=self.mock_provider):
            self.ai_generator = AIGenerationLayer()
    
    def test_generate_headline_only(self):
        """Test headline generation only."""
        marketing_context = {
            "tone_analysis": {"primary_tone": "professional", "sentiment": "neutral"},
            "keyword_patterns": {"industry_keywords": ["technology"]},
            "regional_info": {"primary_region": "San Francisco"}
        }
        
        result = self.ai_generator.generate_headline_only(marketing_context)
        
        self.assertEqual(result.content_type, ContentType.HEADLINE)
        self.assertEqual(result.status, ContentStatus.GENERATED)
        self.assertGreater(result.quality_score, 0)
        self.mock_provider.generate_content.assert_called_once()
    
    def test_generate_ad_text_only(self):
        """Test ad text generation only."""
        marketing_context = {
            "tone_analysis": {"primary_tone": "local", "sentiment": "positive"},
            "keyword_patterns": {"industry_keywords": ["food"]},
            "regional_info": {"primary_region": "Chicago"}
        }
        
        result = self.ai_generator.generate_ad_text_only(marketing_context)
        
        self.assertEqual(result.content_type, ContentType.AD_TEXT)
        self.assertEqual(result.status, ContentStatus.GENERATED)
        self.assertGreater(result.quality_score, 0)
    
    def test_generate_hashtags_only(self):
        """Test hashtag generation only."""
        # Mock provider to return hashtags
        self.mock_provider.generate_content.return_value = "#tech #innovation #software #digital #growth"
        
        marketing_context = {
            "tone_analysis": {"primary_tone": "technical", "sentiment": "neutral"},
            "keyword_patterns": {"technology_keywords": ["tech", "software"]},
            "regional_info": {"primary_region": "Silicon Valley"}
        }
        
        result = self.ai_generator.generate_hashtags_only(marketing_context)
        
        self.assertIsInstance(result, list)
        self.assertGreater(len(result), 0)
        for hashtag in result:
            self.assertEqual(hashtag.content_type, ContentType.HASHTAGS)
    
    def test_generate_cta_only(self):
        """Test CTA generation only."""
        marketing_context = {
            "tone_analysis": {"primary_tone": "corporate", "sentiment": "positive"},
            "keyword_patterns": {"industry_keywords": ["finance"]},
            "regional_info": {"primary_region": "New York"}
        }
        
        result = self.ai_generator.generate_cta_only(marketing_context)
        
        self.assertEqual(result.content_type, ContentType.CTA)
        self.assertEqual(result.status, ContentStatus.GENERATED)
        self.assertGreater(result.quality_score, 0)
    
    def test_generate_complete_content(self):
        """Test complete content generation."""
        marketing_context = {
            "tone_analysis": {
                "primary_tone": "professional",
                "sentiment": "positive",
                "confidence": 0.8
            },
            "keyword_patterns": {
                "industry_keywords": ["technology"],
                "technology_keywords": ["software", "digital"]
            },
            "regional_info": {
                "primary_region": "San Francisco Bay Area",
                "region_type": "urban"
            }
        }
        
        result = self.ai_generator.generate_content(marketing_context)
        
        self.assertIsNotNone(result.headline)
        self.assertIsNotNone(result.ad_text)
        self.assertIsNotNone(result.hashtags)
        self.assertIsNotNone(result.cta)
        self.assertIsNotNone(result.overall_quality)
        self.assertGreater(result.overall_quality.overall_score, 0)
    
    def test_content_cleaning(self):
        """Test content cleaning functionality."""
        # Test removing quotes
        cleaned = self.ai_generator._clean_content('"Test content"')
        self.assertEqual(cleaned, "Test content")
        
        # Test removing extra whitespace
        cleaned = self.ai_generator._clean_content("  Test   content  ")
        self.assertEqual(cleaned, "Test content")
    
    def test_hashtag_parsing(self):
        """Test hashtag parsing functionality."""
        # Test extracting hashtags
        hashtags = self.ai_generator._parse_hashtags("#tech #innovation #software")
        self.assertEqual(len(hashtags), 3)
        self.assertIn("#tech", hashtags)
        
        # Test limiting to 5 hashtags
        many_hashtags = "#one #two #three #four #five #six #seven"
        hashtags = self.ai_generator._parse_hashtags(many_hashtags)
        self.assertEqual(len(hashtags), 5)
    
    def test_content_validation(self):
        """Test content validation functionality."""
        context = {"tone_analysis": {"primary_tone": "professional"}}
        
        # Test headline validation
        good_headline = "Innovative Tech Solutions"
        score = self.ai_generator._validate_headline(good_headline, context)
        self.assertGreater(score, 0.5)
        
        # Test headline too long
        long_headline = "This is a very long headline that exceeds the recommended character limit for headlines"
        score = self.ai_generator._validate_headline(long_headline, context)
        self.assertLess(score, 1.0)
        
        # Test hashtag validation
        good_hashtag = "#technology"
        score = self.ai_generator._validate_hashtag(good_hashtag, context)
        self.assertGreater(score, 0.5)
        
        # Test CTA validation
        good_cta = "Get Started Today"
        score = self.ai_generator._validate_cta(good_cta, context)
        self.assertGreater(score, 0.5)
    
    def test_statistics_tracking(self):
        """Test statistics tracking."""
        initial_stats = self.ai_generator.get_statistics()
        self.assertEqual(initial_stats["statistics"]["total_generated"], 0)
        
        # Generate content to update stats
        marketing_context = {
            "tone_analysis": {"primary_tone": "professional"},
            "keyword_patterns": {"industry_keywords": ["tech"]},
            "regional_info": {"primary_region": "SF"}
        }
        
        self.ai_generator.generate_content(marketing_context)
        
        updated_stats = self.ai_generator.get_statistics()
        self.assertEqual(updated_stats["statistics"]["total_generated"], 1)
        self.assertEqual(updated_stats["statistics"]["successful"], 1)
    
    def test_provider_error_handling(self):
        """Test error handling when provider fails."""
        self.mock_provider.generate_content.side_effect = ProviderError("API Error")
        
        marketing_context = {
            "tone_analysis": {"primary_tone": "professional"},
            "keyword_patterns": {"industry_keywords": ["tech"]},
            "regional_info": {"primary_region": "SF"}
        }
        
        with self.assertRaises(AIGenerationError):
            self.ai_generator.generate_content(marketing_context)


class TestGeminiProvider(unittest.TestCase):
    """Test cases for GeminiProvider class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.config = {
            "api_key": "test_api_key",
            "model_name": "gemini-1.5-flash",
            "temperature": 0.7
        }
    
    @patch('ai_generation_layer.providers.gemini_provider.genai')
    def test_provider_initialization(self, mock_genai):
        """Test provider initialization."""
        provider = GeminiProvider(self.config)
        
        self.assertEqual(provider.api_key, "test_api_key")
        self.assertEqual(provider.model_name, "gemini-1.5-flash")
        self.assertEqual(provider.temperature, 0.7)
        mock_genai.configure.assert_called_once_with(api_key="test_api_key")
    
    def test_provider_initialization_without_api_key(self):
        """Test provider initialization without API key."""
        config = {"model_name": "gemini-1.5-flash"}
        
        with self.assertRaises(ProviderError):
            GeminiProvider(config)
    
    @patch('ai_generation_layer.providers.gemini_provider.genai')
    def test_generate_content(self, mock_genai):
        """Test content generation."""
        # Mock the model and response
        mock_model = Mock()
        mock_response = Mock()
        mock_response.text = "Generated content"
        mock_response.prompt_feedback = None
        mock_model.generate_content.return_value = mock_response
        mock_genai.GenerativeModel.return_value = mock_model
        
        provider = GeminiProvider(self.config)
        result = provider.generate_content("Test prompt")
        
        self.assertEqual(result, "Generated content")
        mock_model.generate_content.assert_called_once()
    
    @patch('ai_generation_layer.providers.gemini_provider.genai')
    def test_generate_structured_content(self, mock_genai):
        """Test structured content generation."""
        # Mock the model and response
        mock_model = Mock()
        mock_response = Mock()
        mock_response.text = '{"key": "value"}'
        mock_response.prompt_feedback = None
        mock_model.generate_content.return_value = mock_response
        mock_genai.GenerativeModel.return_value = mock_model
        
        provider = GeminiProvider(self.config)
        result = provider.generate_structured_content("Test prompt", "json")
        
        self.assertEqual(result, {"key": "value"})
    
    @patch('ai_generation_layer.providers.gemini_provider.genai')
    def test_is_available(self, mock_genai):
        """Test provider availability check."""
        # Mock the model and response
        mock_model = Mock()
        mock_response = Mock()
        mock_response.text = "OK"
        mock_response.prompt_feedback = None
        mock_model.generate_content.return_value = mock_response
        mock_genai.GenerativeModel.return_value = mock_model
        
        provider = GeminiProvider(self.config)
        self.assertTrue(provider.is_available())
    
    @patch('ai_generation_layer.providers.gemini_provider.genai')
    def test_get_model_info(self, mock_genai):
        """Test getting model information."""
        provider = GeminiProvider(self.config)
        info = provider.get_model_info()
        
        self.assertEqual(info["provider"], "gemini")
        self.assertEqual(info["model_name"], "gemini-1.5-flash")
        self.assertEqual(info["temperature"], 0.7)
        self.assertTrue(info["api_key_configured"])


class TestPromptTemplates(unittest.TestCase):
    """Test cases for PromptTemplates class."""
    
    def setUp(self):
        """Set up test fixtures."""
        from ai_generation_layer.templates.prompt_templates import PromptTemplates
        self.templates = PromptTemplates()
    
    def test_generate_headline_prompt(self):
        """Test headline prompt generation."""
        context = {
            "tone_analysis": {"primary_tone": "local", "sentiment": "positive"},
            "keyword_patterns": {"industry_keywords": ["food"]},
            "regional_info": {"primary_region": "Chicago"}
        }
        
        prompt = self.templates.generate_headline_prompt(context)
        
        self.assertIsInstance(prompt, str)
        self.assertIn("headline", prompt.lower())
        self.assertIn("local", prompt.lower())
        self.assertIn("60 characters", prompt)
    
    def test_generate_ad_text_prompt(self):
        """Test ad text prompt generation."""
        context = {
            "tone_analysis": {"primary_tone": "corporate", "sentiment": "positive"},
            "keyword_patterns": {"industry_keywords": ["technology"]},
            "regional_info": {"primary_region": "San Francisco"}
        }
        
        prompt = self.templates.generate_ad_text_prompt(context)
        
        self.assertIsInstance(prompt, str)
        self.assertIn("ad text", prompt.lower())
        self.assertIn("2-3 sentences", prompt)
    
    def test_generate_hashtags_prompt(self):
        """Test hashtag prompt generation."""
        context = {
            "tone_analysis": {"primary_tone": "technical", "sentiment": "neutral"},
            "keyword_patterns": {"technology_keywords": ["ai", "software"]},
            "regional_info": {"primary_region": "Silicon Valley"}
        }
        
        prompt = self.templates.generate_hashtags_prompt(context)
        
        self.assertIsInstance(prompt, str)
        self.assertIn("hashtag", prompt.lower())
        self.assertIn("3-5", prompt)
    
    def test_generate_cta_prompt(self):
        """Test CTA prompt generation."""
        context = {
            "tone_analysis": {"primary_tone": "professional", "sentiment": "positive"},
            "keyword_patterns": {"industry_keywords": ["finance"]},
            "regional_info": {"primary_region": "New York"}
        }
        
        prompt = self.templates.generate_cta_prompt(context)
        
        self.assertIsInstance(prompt, str)
        self.assertIn("call-to-action", prompt.lower())
        self.assertIn("50 characters", prompt)


if __name__ == "__main__":
    unittest.main()
