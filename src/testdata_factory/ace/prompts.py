"""ACE (Agentic Context Engineering) prompts for LLM integration."""

SCHEMA_ANALYSIS_PROMPT = """
<dataset_analysis_task>
You are analyzing a database schema to prepare for test data generation.

<schema_ddl>
{schema_ddl}
</schema_ddl>

<production_examples>
{formatted_examples}
</production_examples>

<user_provided_rules>
{user_rules}
</user_provided_rules>

<analysis_required>
1. RELATIONSHIP INFERENCE
   - Identify implicit foreign key relationships not in the schema
   - Look for naming patterns (customer_id, cust_id, custId)
   - Detect lookup tables vs transactional tables
   - Identify bridge tables for many-to-many relationships

2. COLUMN SEMANTIC ANALYSIS
   For each column, determine:
   - Semantic type (email, phone, SSN, currency, date, enum, etc.)
   - Format patterns from examples (regex if applicable)
   - Value constraints (ranges, allowed values, length limits)
   - Uniqueness requirements
   - Nullability patterns (when is it null in practice?)

3. DATA DEPENDENCY GRAPH
   - Determine generation order (which tables must be populated first)
   - Identify cascading constraints
   - Detect circular dependencies (if any)

4. BUSINESS RULE EXTRACTION
   From examples and user rules, identify:
   - Aggregate constraints (sum, count, balance rules)
   - Temporal ordering requirements
   - Cross-table validation rules
   - Statistical distributions to match

5. GENERATION STRATEGY RECOMMENDATIONS
   For each column, suggest best generation method:
   - SEQUENCE: auto-increment, UUID
   - FAKER: use Faker library for standard types
   - LOOKUP: reference from parent table
   - FORMULA: computed from other columns
   - ENUM: pick from fixed set
   - PATTERN: regex-based generation
   - LLM: complex context-dependent generation

Provide your analysis in structured JSON format matching the DatasetTemplate schema.
</analysis_required>
</dataset_analysis_task>
"""

TEMPLATE_REFINEMENT_PROMPT = """
<template_refinement_task>

<current_template>
{current_template_json}
</current_template>

<generated_sample_with_issues>
{highlighted_issues}
</generated_sample_with_issues>

<user_feedback>
{formatted_corrections}
</user_feedback>

<task>
Analyze each correction and:

1. Classify the issue type:
   - CONSTRAINT_MISSING: constraint was not captured
   - PATTERN_WRONG: wrong format/pattern learned
   - RELATIONSHIP_ERROR: FK or dependency issue
   - BUSINESS_RULE: violated domain logic
   - DATA_QUALITY: realistic but not appropriate for context

2. For each issue, propose SPECIFIC template updates:
   - New constraints to add
   - Pattern corrections
   - Generation strategy changes
   - Additional validation rules

3. Extract generalizable patterns:
   - If "email domain" issue, apply to all email columns
   - If temporal issue, check all date relationships

4. Suggest proactive improvements:
   - Additional constraints to prevent similar issues
   - Cross-validation rules
   - Edge case coverage

Provide updated template sections in JSON format, organized by table and column.
</task>

</template_refinement_task>
"""

COLUMN_SEMANTIC_INFERENCE_PROMPT = """
<column_semantic_inference>

<column_info>
Column Name: {column_name}
SQL Type: {sql_type}
Is Nullable: {is_nullable}
Example Values: {example_values}
</column_info>

<task>
Analyze the column and determine:

1. Semantic Type: What kind of real-world data does this represent?
   Options: email, phone, ssn, url, uuid, currency, date, timestamp,
            address, name, enum, text, number, json, boolean

2. Generation Strategy: What's the best way to generate this data?
   Options: sequence, faker, pattern, lookup, formula, enum, static

3. Generation Config: Specific configuration for the chosen strategy
   Example for faker: {{"provider": "email", "locale": "en_US"}}
   Example for pattern: {{"pattern": "ORD-{{YYYY}}-{{sequential:5}}"}}
   Example for enum: {{"values": ["active", "inactive", "pending"]}}

4. Constraints: Any constraints on valid values
   Example: {{"min": 0, "max": 100, "unique": true}}

Provide your analysis in JSON format:
{{
  "semantic_type": "...",
  "generation_strategy": "...",
  "generation_config": {{...}},
  "constraints": {{...}}
}}
</task>

</column_semantic_inference>
"""

RELATIONSHIP_DETECTION_PROMPT = """
<relationship_detection>

<table_schemas>
{table_schemas}
</table_schemas>

<explicit_foreign_keys>
{foreign_keys}
</explicit_foreign_keys>

<task>
Analyze the table schemas and detect relationships:

1. Implicit Foreign Keys:
   - Look for column naming patterns (e.g., customer_id, cust_id, customerId)
   - Match against primary keys in other tables
   - Consider suffix patterns (_id, _key, _fk, Id, Key)

2. Relationship Types:
   - one_to_one: Unique constraint on FK column
   - one_to_many: Standard FK relationship
   - many_to_many: Bridge table with two FKs

3. Cardinality Estimation:
   - Based on business logic, what's a realistic cardinality?
   - Example: "Each customer has 1-5 orders"
   - Example: "Each order has 2-10 line items"

4. Generation Order:
   - Determine the correct order to generate tables
   - Parent tables must be generated before children
   - Detect any circular dependencies

Provide your analysis in JSON format:
{{
  "relationships": [
    {{
      "parent_table": "...",
      "child_table": "...",
      "relationship_type": "...",
      "join_columns": [{{" parent": "...", "child": "..."}}],
      "is_explicit": true/false,
      "cardinality_rule": "..."
    }}
  ],
  "generation_order": ["table1", "table2", "table3"]
}}
</task>

</relationship_detection>
"""

DATA_QUALITY_VALIDATION_PROMPT = """
<data_quality_validation>

<template>
{template_json}
</template>

<generated_sample>
{generated_data}
</generated_sample>

<task>
Validate the generated sample data against the template and business logic:

1. Schema Compliance:
   - Data types match
   - Nullability rules followed
   - Unique constraints satisfied
   - FK relationships valid

2. Business Logic:
   - Values are realistic for their context
   - Relationships make sense
   - Aggregate constraints satisfied
   - Temporal ordering correct

3. Data Quality Issues:
   - Identify any suspicious patterns
   - Flag unrealistic combinations
   - Check for edge cases
   - Verify statistical distributions

Provide validation results in JSON format:
{{
  "valid": true/false,
  "errors": [
    {{
      "severity": "error",
      "table": "...",
      "column": "...",
      "issue": "...",
      "sample_value": "..."
    }}
  ],
  "warnings": [
    {{
      "severity": "warning",
      "table": "...",
      "column": "...",
      "issue": "...",
      "suggestion": "..."
    }}
  ]
}}
</task>

</data_quality_validation>
"""
