Name:           python-webauthn
Version:        2.8.0
Release:        1%{?dist}
Summary:        Pythonic WebAuthn

License:        BSD-3-Clause
URL:            https://github.com/duo-labs/py_webauthn
BuildArch:      noarch
# NOTE: pypi source is incomplete (is missing test files)
# Source0:        %%{pypi_source webauthn}
Source0:        https://github.com/duo-labs/py_webauthn/archive/v%{version}/%{name}-%{version}.tar.gz

BuildRequires:  python3-devel
# For tests
BuildRequires:  python3dist(pytest)

%global _description %{expand:
A Python3 implementation of the server-side of the WebAuthn API focused
on making it easy to leverage the power of WebAuthn.
}

%description  %_description


%package -n python3-webauthn
Summary:        %{summary}

%description -n python3-webauthn  %_description


%generate_buildrequires
%pyproject_buildrequires


%prep
%autosetup -p1 -n py_webauthn-%{version}


%build
%pyproject_wheel


%install
%pyproject_install
%pyproject_save_files -l webauthn


%check
# NOTE: some tests rely on SHA-1 signatures, which are disabled by default in Fedora
# https://fedoraproject.org/wiki/SHA1SignaturesGuidance
export OPENSSL_ENABLE_SHA1_SIGNATURES=1
%pytest


%files -n python3-webauthn -f %{pyproject_files}
%doc README.md


%changelog
* Sat Oct 17 2026 Sandro Mani <manisandro@gmail.com> - 2.8.0-1
- Initial package
