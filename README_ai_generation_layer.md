# AI Generation Layer Module

A flexible AI-powered content generation system that creates marketing content from processed context data using multiple LLM providers with easy swapping capabilities.

## Features

- **Content Generation**: Headlines, ad text, hashtags, and CTAs
- **Provider-Agnostic**: Easy swapping between LLM providers
- **Gemini Flash Integration**: Built-in support for Google's Gemini Flash model
- **Template-Based Prompts**: Sophisticated prompt engineering for different content types
- **Content Validation**: Quality scoring and validation for generated content
- **Configuration Management**: Flexible configuration with environment variable support
- **Statistics Tracking**: Built-in generation statistics and monitoring

## Architecture

```
ai_generation_layer/
├── __init__.py                 # Main module exports
├── config.py                   # Configuration management
├── exceptions.py               # Custom exceptions
├── core/
│   ├── __init__.py
│   └── ai_generation_layer.py  # Main orchestrator class
├── providers/
│   ├── __init__.py
│   └── gemini_provider.py      # Gemini Flash LLM provider
├── templates/
│   ├── __init__.py
│   └── prompt_templates.py     # Prompt template system
└── models/
    ├── __init__.py
    ├── content_types.py        # Data models and enums
    └── base.py                 # Base provider/validator classes

examples/
├── ai_generation_example.py    # Basic usage examples
└── complete_workflow_example.py # Complete workflow example

tests/
└── test_ai_generation_layer.py # Unit tests

env.example                     # Environment variable template
README_ai_generation_layer.md   # Documentation
```

## Quick Start

### 1. Environment Setup

Create a `.env` file (copy from `env.example`):
```bash
GEMINI_API_KEY=your_gemini_api_key_here
AI_GEN_TEMPERATURE=0.7
AI_GEN_MAX_TOKENS=1024
```

### 2. Basic Usage

```python
from ai_generation_layer import AIGenerationLayer

# Initialize with default configuration
ai_generator = AIGenerationLayer()

# Sample marketing context (from Processing Layer)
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

# Generate complete marketing content
generated_content = ai_generator.generate_content(marketing_context)

print(f"Headline: {generated_content.headline.content}")
print(f"Ad Text: {generated_content.ad_text.content}")
print(f"Hashtags: {generated_content.get_hashtags_text()}")
print(f"CTA: {generated_content.cta.content}")
print(f"Quality Score: {generated_content.overall_quality.overall_score:.2f}")
```

## Content Types

### Headlines
- Short, catchy headlines (under 60 characters)
- Tone-appropriate language
- Benefit-focused messaging
- Attention-grabbing elements

### Ad Text
- 2-3 sentences maximum
- Benefit-focused content
- Urgency and desire creation
- Conversational and engaging

### Hashtags
- 3-5 relevant hashtags
- Mix of industry-specific and trending
- Proper hashtag format
- Location-based when appropriate

### CTAs (Call-to-Action)
- Under 50 characters
- Action-oriented language
- Urgency or incentive creation
- Specific action guidance

## Provider System

### Gemini Flash Provider

Built-in support for Google's Gemini Flash model:

```python
from ai_generation_layer import GeminiProvider

# Initialize provider
provider = GeminiProvider({
    "api_key": "your_api_key",  # or set GEMINI_API_KEY env var
    "temperature": 0.7,
    "max_output_tokens": 1024
})

# Generate content
content = provider.generate_content("Create a catchy headline for a tech startup")
```

### Custom Providers

Implement custom providers by extending `BaseLLMProvider`:

```python
from ai_generation_layer.models.base import BaseLLMProvider

class CustomProvider(BaseLLMProvider):
    def generate_content(self, prompt: str, **kwargs) -> str:
        # Your custom implementation
        pass
    
    def is_available(self) -> bool:
        # Check if provider is available
        pass
```

## Configuration

### Environment Variables

```bash
# Required
GEMINI_API_KEY=your_api_key_here

# Optional
AI_GEN_MODEL_NAME=gemini-1.5-flash
AI_GEN_TEMPERATURE=0.7
AI_GEN_MAX_TOKENS=1024
AI_GEN_LOG_LEVEL=INFO
AI_GEN_CACHE_RESPONSES=false
AI_GEN_MAX_GENERATION_TIME=30.0
```

### Configuration File

```python
from ai_generation_layer.config import AIGenerationConfigManager

# Load from file
config = AIGenerationConfigManager.load_from_file("config.json")

# Load from environment
config = AIGenerationConfigManager.load_from_environment()

# Custom configuration
config = {
    "provider": {
        "temperature": 0.9,  # More creative
        "max_output_tokens": 512
    },
    "templates": {
        "tone_weights": {
            "local": 0.6,
            "corporate": 0.2,
            "technical": 0.2
        }
    }
}

ai_generator = AIGenerationLayer(config)
```

## Individual Content Generation

Generate specific content types only:

```python
# Generate individual pieces
headline = ai_generator.generate_headline_only(marketing_context)
ad_text = ai_generator.generate_ad_text_only(marketing_context)
hashtags = ai_generator.generate_hashtags_only(marketing_context)
cta = ai_generator.generate_cta_only(marketing_context)

print(f"Headline: {headline.content}")
print(f"Quality: {headline.quality_score:.2f}")
```

## Content Quality Analysis

Built-in quality scoring and analysis:

```python
generated_content = ai_generator.generate_content(marketing_context)

quality = generated_content.overall_quality
print(f"Overall Quality: {quality.overall_score:.2f}")
print(f"Readability: {quality.readability_score:.2f}")
print(f"Engagement: {quality.engagement_score:.2f}")
print(f"Brand Alignment: {quality.brand_alignment_score:.2f}")

if quality.quality_issues:
    print("Issues:", quality.quality_issues)

if quality.suggestions:
    print("Suggestions:", quality.suggestions)
```

## Integration with Processing Layer

Complete workflow integration:

```python
from input_layer import InputLayer, InputType
from processing_layer import ProcessingLayer
from ai_generation_layer import AIGenerationLayer

# Initialize all layers
input_layer = InputLayer()
processing_layer = ProcessingLayer()
ai_generator = AIGenerationLayer()

# Process raw data
processed_results = []
processed_results.append(input_layer.process_single("Tech Solutions Inc.", InputType.COMPETITOR_NAME).to_dict())
processed_results.append(input_layer.process_single("#technology #innovation", InputType.HASHTAG).to_dict())
processed_results.append(input_layer.process_single("94102", InputType.ZIP_CODE).to_dict())

# Build marketing context
marketing_context = processing_layer.build_context(processed_results)

# Generate content
generated_content = ai_generator.generate_content(marketing_context.to_dict())

print(generated_content.generate_summary())
```

## Export and Serialization

Export generated content for AI processing:

```python
# Export as dictionary
content_dict = generated_content.to_dict()

# Export as JSON
import json
json_content = json.dumps(content_dict, indent=2)

# Generate summary
summary = generated_content.generate_summary()
```

## Statistics and Monitoring

Track generation performance:

```python
# Get statistics
stats = ai_generator.get_statistics()
print(f"Success Rate: {stats['success_rate']:.1f}%")
print(f"Total Generated: {stats['statistics']['total_generated']}")

# Content type breakdown
content_types = stats['statistics']['content_types']
for content_type, counts in content_types.items():
    print(f"{content_type}: {counts['successful']}/{counts['generated']} successful")

# Reset statistics
ai_generator.reset_statistics()
```

## Prompt Templates

The system uses sophisticated prompt templates that adapt based on:

- **Tone Analysis**: Local, corporate, technical, professional tones
- **Industry Context**: Technology, healthcare, finance, retail, etc.
- **Regional Information**: Urban, suburban, rural market characteristics
- **Keyword Patterns**: Industry keywords, technology terms, business types

Templates automatically adjust language, style, and focus based on the marketing context.

## Error Handling

Comprehensive error handling with custom exceptions:

```python
from ai_generation_layer.exceptions import AIGenerationError, ProviderError

try:
    generated_content = ai_generator.generate_content(marketing_context)
except ProviderError as e:
    print(f"Provider error: {e}")
except AIGenerationError as e:
    print(f"Generation error: {e}")
```

## Testing

Run the test suite:

```bash
python -m pytest tests/test_ai_generation_layer.py -v
```

## Examples

See the `examples/` directory for comprehensive usage examples:

- `ai_generation_example.py`: Basic usage and individual content generation
- `complete_workflow_example.py`: Full integration with Input and Processing layers

## API Reference

### AIGenerationLayer Class

Main orchestrator for content generation.

#### Methods

- `generate_content(marketing_context)`: Generate complete marketing content
- `generate_headline_only(marketing_context)`: Generate headline only
- `generate_ad_text_only(marketing_context)`: Generate ad text only
- `generate_hashtags_only(marketing_context)`: Generate hashtags only
- `generate_cta_only(marketing_context)`: Generate CTA only
- `get_statistics()`: Get generation statistics
- `reset_statistics()`: Reset statistics

### GeneratedContent Class

Complete set of generated marketing content.

#### Properties

- `headline`: ContentPiece with headline
- `ad_text`: ContentPiece with ad text
- `hashtags`: List of ContentPiece objects with hashtags
- `cta`: ContentPiece with CTA
- `overall_quality`: ContentQuality object with quality metrics

#### Methods

- `get_hashtags_text()`: Get hashtags as single string
- `generate_summary()`: Generate human-readable summary
- `to_dict()`: Convert to dictionary for serialization

### ContentPiece Class

Individual piece of generated content.

#### Properties

- `content_type`: Type of content (headline, ad_text, hashtags, cta)
- `content`: Generated content string
- `status`: Content status (generated, validated, etc.)
- `quality_score`: Quality score (0.0 to 1.0)
- `metadata`: Additional metadata

### ContentQuality Class

Quality metrics for generated content.

#### Properties

- `readability_score`: Content readability score
- `engagement_score`: Engagement potential score
- `brand_alignment_score`: Brand alignment score
- `tone_consistency_score`: Tone consistency score
- `length_appropriateness`: Length appropriateness score
- `overall_score`: Overall quality score
- `quality_issues`: List of identified issues
- `suggestions`: List of improvement suggestions

## License

MIT License - see LICENSE file for details.
