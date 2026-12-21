Name:           python-genai-prices
Version:        0.4.0
Release:        %autorelease
Summary:        Calculate prices for calling LLM inference APIs

License:        MIT
URL:            https://github.com/pydantic/genai-prices
Source:         https://github.com/pydantic/genai-prices/archive/v%{version}/genai-prices-%{version}.tar.gz

BuildSystem:    pyproject
BuildOption(generate_buildrequires): --directory packages/python --extras cli
BuildOption(build): --directory packages/python
BuildOption(install):  --assert-license genai_prices

BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  tomcli
# tests
BuildRequires:  python3-pytest
BuildRequires:  python3-ruamel-yaml
BuildRequires:  python3-time-machine
BuildRequires:  python3-pyyaml

%global _description %{expand:
Calculate prices for calling LLM inference APIs.
}

%description %_description

%package -n     python3-genai-prices
Summary:        %{summary}

%description -n python3-genai-prices %_description

%pyproject_extras_subpkg -n python3-genai-prices cli
# this is content of files section of the subpackage
%{_bindir}/genai-prices

%prep -a
# project uses uv-dynamic-versioning, but I want to avoid it.
# patch pyproject.toml to fallback to specified version
tomcli set packages/python/pyproject.toml str \
        tool.uv-dynamic-versioning.fallback-version '%{version}'


%check -a
# The test suite imports the unpublished in-tree helper package "prices"
# (sources in prices/src/prices). The data directory prices/ in the build
# root otherwise shadows it as a namespace package.
export PYTHONPATH="%{buildroot}%{python3_sitelib}:%{buildroot}%{python3_sitearch}:$PWD/prices/src"
%pytest tests/ \
  --ignore-glob=tests/test_source_*.py \
  --ignore=tests/test_update_prices.py \
  --ignore=tests/test_build_metadata.py \
  --ignore=tests/test_frozen_v1_data.py \
  --ignore=tests/test_lifecycle.py \
  --ignore=tests/test_price_discrepancies.py \
  --ignore=tests/test_price_import_history.py \
  --ignore=tests/test_provider_array_integration.py \
  --ignore=tests/test_schema_compatibility.py \
  --ignore=tests/test_units.py \
  --ignore=tests/test_cli.py \
  --ignore=tests/test_custom_prices.py \
  --ignore=tests/test_end_to_end.py \
  --ignore=tests/test_extract_usage.py \
  --ignore=tests/test_maintenance_commands.py \
  --ignore=tests/test_model_matching.py \
  --ignore=tests/test_package_schema.py \
  --ignore=tests/test_pipeline_build.py \
  --ignore=tests/test_price_calc.py \
  --ignore=tests/test_price_context.py \
  --ignore=tests/test_proposed_start_dates.py \
  --ignore=tests/test_provider_matching.py \
  --ignore=tests/test_tiered_pricing.py \
  --ignore=tests/test_price_update_workflows.py \
  --ignore=tests/test_price_update_finisher.py \
  --ignore=tests/test_hourly_price_reconciliation.py \
  --ignore=tests/test_price_update_branch.py


%files -n python3-genai-prices -f %{pyproject_files}
%{_bindir}/genai-prices
%doc README.md
# this is part of cli subpackage
%exclude %{_bindir}/genai-prices

%changelog
%autochangelog
