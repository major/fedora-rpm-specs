Name:           python-pydantic-ai-slim
Version:        2.85.0
Release:        %autorelease
Summary:        AI Agent Framework, the Pydantic way, slim package

License:        MIT
URL:            https://github.com/pydantic/pydantic-ai/tree/main/pydantic_ai_slim
Source:         %{pypi_source pydantic_ai_slim}

BuildSystem:    pyproject
BuildOption(install):  --assert-license pydantic_ai
# TODO - start withi minimal and add more later
#BuildOption(generate_buildrequires): --extras ag-ui,anthropic,bedrock,bedrock-mantle,cerebras,cli,cohere,crusoe,dbos,duckduckgo,elevenlabs-agents-realtime,elevenlabs-realtime,evals,exa,google,google-realtime,groq,huggingface,logfire,mcp,mcp-tasks,mistral,openai,openai-realtime,openrouter,prefect,realtime,retries,sentence-transformers,snowflake,spec,tavily,temporal,typesafe,ui,voyageai,web,web-fetch,xai,xai-realtime,zai
#TODO - this is optimum
#BuildOption(generate_buildrequires): --extras anthropic,cli,evals,google,logfire,mcp,mistral,openai,web
BuildOption(generate_buildrequires): --extras cli,google,mcp,mistral,openai,web
# Skip import check for modules needing extras we do not build with. 
# Must stay on a single line - %%pyproject_check_import cannot parse multiline args.
BuildOption(check): -e pydantic_ai.common_tools.duckduckgo -e pydantic_ai.common_tools.exa -e pydantic_ai.common_tools.tavily -e pydantic_ai.common_tools.web_fetch -e pydantic_ai.durable_exec.dbos -e pydantic_ai.durable_exec.hatchet -e pydantic_ai.durable_exec.prefect -e pydantic_ai.durable_exec.temporal -e pydantic_ai.embeddings.cloudflare -e pydantic_ai.embeddings.cohere -e pydantic_ai.embeddings.openai -e pydantic_ai.embeddings.sentence_transformers -e pydantic_ai.embeddings.voyageai -e pydantic_ai.images.openai -e pydantic_ai.images.xai -e pydantic_ai.mcp -e pydantic_ai.models.anthropic -e pydantic_ai.models.bedrock_mantle -e pydantic_ai.models.cerebras -e pydantic_ai.models.claude_agent -e pydantic_ai.models.cloudflare -e pydantic_ai.models.cohere -e pydantic_ai.models.crusoe -e pydantic_ai.models.deepseek -e pydantic_ai.models.github_copilot -e pydantic_ai.models.groq -e pydantic_ai.models.mcp_sampling -e pydantic_ai.models.ollama -e pydantic_ai.models.openai -e pydantic_ai.models.openai_codex -e pydantic_ai.models.openrouter -e pydantic_ai.models.openrouter_decisions -e pydantic_ai.models.snowflake -e pydantic_ai.models.typesafe -e pydantic_ai.models.xai -e pydantic_ai.models.zai -e pydantic_ai.providers.anthropic -e pydantic_ai.providers.claude_agent -e pydantic_ai.providers.cohere -e pydantic_ai.providers.groq -e pydantic_ai.providers.typesafe -e pydantic_ai.providers.voyageai -e pydantic_ai.providers.xai -e pydantic_ai.realtime.azure -e pydantic_ai.realtime.elevenlabs -e pydantic_ai.realtime.openai -e pydantic_ai.realtime.openai_live -e pydantic_ai.realtime.xai -e pydantic_ai.transcription.cohere -e pydantic_ai.transcription.groq -e pydantic_ai.transcription.openai -e pydantic_ai.ui.ag_ui -e pydantic_ai.realtime.fishaudio_agents

BuildArch:      noarch
BuildRequires:  python3-devel
# tests
BuildRequires:  python3-pytest
BuildRequires:  python3-httpx
BuildRequires:  python3-websockets
BuildRequires:  python3-tenacity
BuildRequires:  python3-google-genai
BuildRequires:  python3-huggingface-hub
BuildRequires:  python3-boto3

# Fill in the actual package description to submit package to Fedora
%global _description %{expand:
Pydantic AI core logic with minimal required dependencies.
}

%description %_description

%package -n     python3-pydantic-ai-slim
Summary:        %{summary}

%description -n python3-pydantic-ai-slim %_description

%pyproject_extras_subpkg -n python3-pydantic-ai-slim cli,google,mcp,mistral,openai,web

%prep -a
%pyproject_patch_dependency huggingface-hub:drop_upper
%pyproject_patch_dependency truststore:drop_lower
%pyproject_patch_dependency pydantic-graph:drop_constraints
%pyproject_patch_dependency openai:drop_lower

%files -n python3-pydantic-ai-slim -f %{pyproject_files}
%{_bindir}/pai
%doc README.md

%changelog
%autochangelog
