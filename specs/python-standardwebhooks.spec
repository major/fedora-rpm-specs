Name:           python-standardwebhooks
Version:        1.4.2
Release:        %autorelease
Summary:        Standard Webhooks library for verifying and signing webhooks from Python

License:        MIT
URL:            https://www.standardwebhooks.com/
Source:         https://github.com/standard-webhooks/standard-webhooks/archive/refs/tags/v%{version}.tar.gz

BuildSystem:    pyproject
BuildOption(install):  -l standardwebhooks
BuildOption(generate_buildrequires): -x asymmetric
# for tests
BuildRequires:  python3dist(pytest)

BuildArch:      noarch


%global _description %{expand:
Open source tools and guidelines for sending webhooks easily, securely,
and reliably.
}

%description %_description

%package -n     python3-standardwebhooks
Summary:        %{summary}

%description -n python3-standardwebhooks %_description

%pyproject_extras_subpkg -n python3-standardwebhooks asymmetric


%prep
%autosetup -n standard-webhooks-%{version}/libraries/python
%pyproject_buildrequires

%check -a
%pytest


%files -n python3-standardwebhooks -f %{pyproject_files}
%doc README.md

%changelog
%autochangelog
