Name:           python-mistralai
Version:        3.12.0
Release:        %autorelease
Summary:        Python Client SDK for the Mistral AI API

License:        Apache-2.0
URL:            https://github.com/mistralai/client-python
Source:         %{pypi_source mistralai}

BuildSystem:    pyproject
BuildOption(install):  --assert-license  mistralai
# TOTO - full list of extras. start with low and enable more later
#BuildOption(generate_buildrequires): -x agents,gcp,mcp,realtime,telemetry,workflow-payload-compression,workflow-payload-encryption,workflow-payload-offloading,workflow-payload-offloading-azure,workflow-payload-offloading-gcs,workflow-payload-offloading-s3,voice_agents
BuildOption(generate_buildrequires): --extras gcp,realtime,workflow-payload-encryption,voice_agents
# These modules need optional dependencies (extras) that are not packaged yet
BuildOption(check): -e 'mistralai.extra.mcp*' -e 'mistralai.extra.run*' -e 'mistralai.extra.voice_agents*'

BuildArch:      noarch
BuildRequires:  python3-devel


%global _description %{expand:
Mistral AI API - Chat Completion and Embeddings APIs specification. Create
your account on La Plateforme to get access and read the docs to learn how to
use it.}

%description %_description

%package -n     python3-mistralai
Summary:        %{summary}

%description -n python3-mistralai %_description

#%%pyproject_extras_subpkg -n python3-mistralai agents,gcp,mcp,realtime,telemetry,workflow-payload-compression,workflow-payload-encryption,workflow-payload-offloading,workflow-payload-offloading-azure,workflow-payload-offloading-gcs,workflow-payload-offloading-s3,voice_agents
%pyproject_extras_subpkg -n python3-mistralai gcp,realtime,workflow-payload-encryption

%prep -a
# upstream ships its test suite inside the package
rm -r src/mistralai/extra/tests
%pyproject_patch_dependency google-auth:drop_lower
%pyproject_patch_dependency cryptography:drop_upper

%files -n python3-mistralai -f %{pyproject_files}
%doc README-PYPI.md

%changelog
%autochangelog
