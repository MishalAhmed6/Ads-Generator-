# Processing Layer Module

A comprehensive marketing context analysis system that builds on the Input Layer to detect local tone, extract keyword patterns, and analyze regional information for AI-powered marketing generation.

## Features

- **Tone Analysis**: Detects local vs corporate tone, sentiment analysis, and confidence scoring
- **Keyword Pattern Extraction**: Categorizes keywords by industry, technology, business type, and more
- **Regional Analysis**: Analyzes ZIP codes for geographic, demographic, and market characteristics
- **Context Building**: Combines all analyses into structured context objects for AI generation
- **Modular Architecture**: Individual analyzers can be used separately or together
- **Export Capabilities**: JSON and summary report formats for AI integration

## Architecture

```
processing_layer/
├── __init__.py                 # Main module exports
├── config.py                   # Configuration management
├── exceptions.py               # Custom exceptions
├── core/
│   ├── __init__.py
│   └── processing_layer.py     # Main orchestrator class
├── analyzers/
│   ├── __init__.py
│   ├── tone_analyzer.py        # Tone and sentiment analysis
│   ├── keyword_extractor.py    # Keyword pattern extraction
│   └── regional_analyzer.py    # Regional information analysis
└── models/
    ├── __init__.py
    ├── context_types.py        # Data models and enums
    └── base.py                 # Base analyzer class

examples/
├── processing_layer_example.py # Basic usage examples
└── integrated_example.py       # Complete workflow example

tests/
└── test_processing_layer.py    # Unit tests
```

## Quick Start

```python
from input_layer import InputLayer, InputType
from processing_layer import ProcessingLayer

# Initialize both layers
input_layer = InputLayer()
processing_layer = ProcessingLayer()

# Process raw data through Input Layer
processed_results = []
processed_results.append(input_layer.process_single("Apple Inc.", InputType.COMPETITOR_NAME).to_dict())
processed_results.append(input_layer.process_single("#tech #innovation", InputType.HASHTAG).to_dict())
processed_results.append(input_layer.process_single("10001", InputType.ZIP_CODE).to_dict())

# Build marketing context using Processing Layer
context = processing_layer.build_context(processed_results)

print(f"Primary Tone: {context.tone_analysis.primary_tone.value}")
print(f"Keywords: {len(context.keyword_patterns.get_all_keywords())}")
print(f"Region: {context.regional_info.primary_region}")
```

## Tone Analysis

The ToneAnalyzer detects business tone and sentiment:

- **Tone Types**: Professional, Casual, Formal, Playful, Technical, Local, Corporate
- **Sentiment**: Positive, Negative, Neutral, Mixed
- **Indicators**: Local business indicators, corporate indicators, technical terms
- **Confidence**: Scoring based on indicator strength and alignment

```python
tone_analysis = processing_layer.analyze_tone_only(processed_data)
print(f"Primary Tone: {tone_analysis.primary_tone.value}")
print(f"Sentiment: {tone_analysis.sentiment.value}")
print(f"Local Indicators: {tone_analysis.local_indicators}")
```

## Keyword Pattern Extraction

The KeywordExtractor analyzes and categorizes keywords:

- **Categories**: Industry, Technology, Business Type, Location, Brand Attributes
- **Patterns**: Common patterns, unique patterns, frequency analysis
- **Sources**: Competitor names and hashtags

```python
keyword_patterns = processing_layer.extract_keywords_only(processed_data)
print(f"Industries: {keyword_patterns.industry_keywords}")
print(f"Technologies: {keyword_patterns.technology_keywords}")
print(f"Total Keywords: {len(keyword_patterns.get_all_keywords())}")
```

## Regional Analysis

The RegionalAnalyzer extracts geographic and market information:

- **Region Types**: Urban, Suburban, Rural, Metropolitan
- **Information**: State, metro area, population density
- **Characteristics**: Economic indicators, demographic indicators, market characteristics
- **Features**: Geographic features, market characteristics

```python
regional_info = processing_layer.analyze_regional_only(processed_data)
print(f"Primary Region: {regional_info.primary_region}")
print(f"Region Type: {regional_info.region_type.value}")
print(f"Market Characteristics: {regional_info.market_characteristics}")
```

## Marketing Context

The complete MarketingContext combines all analyses:

```python
context = processing_layer.build_context(processed_data)

# Access all components
tone = context.tone_analysis
keywords = context.keyword_patterns
region = context.regional_info

# Generate summary
summary = context.generate_summary()
print(summary)

# Export for AI generation
json_context = context.to_dict()
```

## Configuration

Customize analyzers with configuration:

```python
config = {
    "tone_analyzer": {
        "local_indicators": ["family", "local", "community"],
        "corporate_indicators": ["corp", "inc", "enterprise"]
    },
    "keyword_extractor": {
        "industry_keywords": {
            "technology": ["tech", "software", "digital"],
            "healthcare": ["health", "medical", "clinic"]
        }
    }
}

processing_layer = ProcessingLayer(config)
```

## Export Formats

Export context for AI generation:

```python
# JSON format for AI processing
json_export = processing_layer.export_context(context, "json")

# Human-readable summary
summary_export = processing_layer.export_context(context, "summary")
print(summary_export)
```

## Integration with Input Layer

The Processing Layer is designed to work seamlessly with the Input Layer:

```python
from input_layer import InputLayer, InputType
from processing_layer import ProcessingLayer

# Complete workflow
input_layer = InputLayer()
processing_layer = ProcessingLayer()

# Process raw inputs
raw_inputs = ["Apple Inc.", "#tech #innovation", "10001"]
input_types = [InputType.COMPETITOR_NAME, InputType.HASHTAG, InputType.ZIP_CODE]

processed_results = []
for data, input_type in zip(raw_inputs, input_types):
    result = input_layer.process_single(data, input_type)
    processed_results.append(result.to_dict())

# Build marketing context
context = processing_layer.build_context(processed_results)
```

## API Reference

### ProcessingLayer Class

Main orchestrator for context analysis.

#### Methods

- `build_context(processed_data)`: Build complete marketing context
- `analyze_tone_only(processed_data)`: Perform tone analysis only
- `extract_keywords_only(processed_data)`: Extract keywords only
- `analyze_regional_only(processed_data)`: Analyze regional info only
- `export_context(context, format)`: Export context (json, summary)
- `get_statistics()`: Get processing statistics

### ToneAnalysis Class

Results of tone and sentiment analysis.

#### Properties

- `primary_tone`: Primary tone type detected
- `secondary_tones`: Additional tone types
- `sentiment`: Sentiment classification
- `confidence`: Analysis confidence score
- `local_indicators`: Local business indicators found
- `corporate_indicators`: Corporate indicators found

### KeywordPatterns Class

Extracted keyword patterns and categorization.

#### Properties

- `industry_keywords`: Industry-related keywords
- `technology_keywords`: Technology-related keywords
- `business_type_keywords`: Business type keywords
- `common_patterns`: Frequently occurring patterns
- `frequency_map`: Keyword frequency mapping

#### Methods

- `get_all_keywords()`: Get all keywords across categories
- `get_category_keywords(category)`: Get keywords for specific category

### RegionalInfo Class

Regional and geographic information.

#### Properties

- `primary_region`: Primary geographic region
- `region_type`: Type of region (urban, suburban, rural)
- `state`: State information
- `metro_area`: Metropolitan area
- `population_density`: Population density classification
- `market_characteristics`: Market characteristics
- `economic_indicators`: Economic indicators

## Testing

```bash
python -m pytest tests/test_processing_layer.py -v
```

## Examples

See the `examples/` directory for comprehensive usage examples:

- `processing_layer_example.py`: Basic usage and individual analyzers
- `integrated_example.py`: Complete Input Layer + Processing Layer workflow

## License

MIT License - see LICENSE file for details.
