Name:           python-eval-type-backport
Version:        0.4.0
Release:        %autorelease
Summary:        Newer typing features for older Python versions

License:        MIT
URL:            https://github.com/alexmojaki/eval_type_backport
Source:         %{pypi_source eval_type_backport}
Patch1:         0001-fix-forwardref-evaluate-attribute-on-python-3.16.patch
Patch2:         0002-pass-type-params-to-eval-type-on-python-3.15.patch
Patch3:         0003-fix-tests-for-python-3.15-3.16.patch

BuildSystem:    pyproject
BuildOption(install):  --assert-license eval_type_backport
BuildOption(generate_buildrequires): --extras tests

BuildArch:      noarch
BuildRequires:  python3-devel


# Fill in the actual package description to submit package to Fedora
%global _description %{expand:
This package makes runtime typing inspection with the typing module possible
with newer syntax in older Python versions. Specifically, this transforms X | Y
into typing.Union[X, Y] and list[X] into typing.List[X] etc. (for all the types
made generic in PEP 585) if the original syntax is not supported in the current
Python version.

For users of Pydantic, merely having this package installed should make
Pydantic models with newer syntax work in older Python versions.
}

%description %_description

%package -n     python3-eval-type-backport
Summary:        %{summary}

%description -n python3-eval-type-backport %_description

%files -n python3-eval-type-backport -f %{pyproject_files}

%check -a
# Patches 1-3 fix the Python 3.15+ type_params requirement and the
# Python 3.16 ForwardRef._evaluate rename, so the full test suite runs.
%pytest

%changelog
%autochangelog
