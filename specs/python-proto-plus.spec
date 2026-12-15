# tests are enabled by default
%bcond_without  tests

%global         srcname     proto-plus
Version:        1.29.0

Name:           python-%{srcname}
Release:        %autorelease
Summary:        Python wrapper around protocol buffers

License:        Apache-2.0
URL:            https://github.com/googleapis/google-cloud-python/tree/main/packages/proto-plus
Source0:        %{pypi_source proto_plus}

BuildArch:      noarch

BuildRequires:  python3-devel

%if %{with tests}
BuildRequires:  python3dist(pytest)
BuildRequires:  python3dist(pytz)
# tests/test_fields_enum.py imports google.type; the "testing" extra would
# pull it in only through google-api-core, which requires this package
BuildRequires:  python3dist(googleapis-common-protos)
%endif

%global _description %{expand:
This is a wrapper around protocol buffers. Protocol buffers is a specification
format for APIs, such as those inside Google. This library provides protocol
buffer message classes and objects that largely behave like native Python
types.}

%description %{_description}


%package -n python3-%{srcname}
Summary:        %{summary}
%description -n python3-%{srcname} %{_description}


%prep
%autosetup -p1 -n proto_plus-%{version}


%generate_buildrequires
%pyproject_buildrequires


%build
%pyproject_wheel


%install
%pyproject_install
%pyproject_save_files proto


%check
%pyproject_check_import

%if %{with tests}
%pytest
%endif


%files -n python3-%{srcname} -f %{pyproject_files}
%doc README.rst


%changelog
%autochangelog
