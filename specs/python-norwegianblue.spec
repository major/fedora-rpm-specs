Name:           python-norwegianblue
Version:        0.27.0
Release:        %autorelease
Summary:        CLI to show end-of-life dates for a number of products

License:        MIT
URL:            https://github.com/hugovk/norwegianblue
Source:         %{pypi_source norwegianblue}

BuildSystem:    pyproject
BuildOption(install):  --assert-license norwegianblue
BuildOption(generate_buildrequires): -x tests

BuildArch:      noarch
BuildRequires:  python3-devel


# Fill in the actual package description to submit package to Fedora
%global _description %{expand:
Python interface to endoflife.date to show end-of-life dates for a number of
products.
}

%description %_description

%package -n     python3-norwegianblue
Summary:        %{summary}

%description -n python3-norwegianblue %_description


%check -a
%pytest


%files -n python3-norwegianblue -f %{pyproject_files}
%{_bindir}/eol
%{_bindir}/norwegianblue
%doc README.md

%changelog
%autochangelog
