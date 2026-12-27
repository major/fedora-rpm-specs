
%global srcname fastprogress

Name: python-%{srcname}
# Versions >= 1.1.0 need fastcore and python-fasthtml, not available in Fedora
Version: 1.0.5
Release: %autorelease
Summary: Progress bar for Jupyter Notebook and console 

License: Apache-2.0
URL: https://github.com/AnswerDotAI/fastprogress
Source0: %{pypi_source}
# Do not print the bars when the output is not a terminal, fixed in 1.1.9
Patch: fastprogress-isatty.patch

BuildArch: noarch

%global _description %{expand:
A Python-based, fast and simple progress bar 
for Jupyter Notebook and console.}

%description %_description

%package -n python3-%{srcname}
Summary:        %{summary}
BuildRequires:  python3-devel
BuildRequires:  python3-pkg-resources

%description -n python3-%{srcname} %_description

%prep
%autosetup -p1 -n %{srcname}-%{version}

%generate_buildrequires
%pyproject_buildrequires

%build
%pyproject_wheel

%install
%pyproject_install

%pyproject_save_files -l %{srcname}

%check
%pyproject_check_import -t

%files -n python3-%{srcname} -f %{pyproject_files}
%doc README.md

%changelog
%autochangelog
