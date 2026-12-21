Name:           python-opentelemetry-sdk
Version:        1.46.1
Release:        %autorelease
Summary:        OpenTelemetry Python SDK

License:        Apache-2.0
URL:            https://github.com/open-telemetry/opentelemetry-python
Source0:        %{pypi_source opentelemetry_sdk}
# Used only in %%check: opentelemetry-test-utils is internal upstream test
# no need for it to be packagaed
Source1:        %{url}/archive/v%{version}/opentelemetry-python-%{version}.tar.gz

BuildArch:      noarch
BuildRequires:  python3-pytest
# test_shutdown spawns the unversioned python
BuildRequires:  python-unversioned-command


%global _description %{expand:
OpenTelemetry Python API and SDK.}

%description %_description

%package -n     python3-opentelemetry-sdk
Summary:        %{summary}

%description -n python3-opentelemetry-sdk %_description


%prep
%autosetup -p1 -n opentelemetry_sdk-%{version}
# Extract only the helper sources, outside tests/ so pytest doesn't collect
# test-utils' own tests
tar -xzf %{SOURCE1} --strip-components=2 \
    opentelemetry-python-%{version}/tests/opentelemetry-test-utils/src


%generate_buildrequires
%pyproject_buildrequires


%build
%pyproject_wheel


%install
%pyproject_install
%pyproject_save_files -l opentelemetry


%check
%pyproject_check_import
export PYTHONPATH=%{buildroot}%{python3_sitelib}:$PWD/opentelemetry-test-utils/src
%pytest tests


%files -n python3-opentelemetry-sdk -f %{pyproject_files}
%doc README.rst


%changelog
%autochangelog
