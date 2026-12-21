Name:           python-types-protobuf
Version:        7.37.0.20261218
Release:        %autorelease
Summary:        Typing stubs for protobuf

# several files copied from mypy-protobuf
# e.g. any_pb2.pyi,api_pb2.pyi, duration_pb2.pyi, ...
# they have BSD-3-Clause
%global upstream_license Apache-2.0
License:        %{upstream_license} AND BSD-3-Clause
URL:            https://github.com/python/typeshed
Source:         %{pypi_source types_protobuf}

BuildSystem:    pyproject
BuildOption(install):  -l google-stubs

BuildArch:      noarch
BuildRequires:  python3-devel


%global _description %{expand:
This is a type stub package for the protobuf
package. It can be used by type checkers to check code that uses protobuf. This
version of types-protobuf aims to provide accurate annotations for
protobuf~=7.37.0.
}

%description %_description

%package -n     python3-types-protobuf
Summary:        %{summary}

%description -n python3-types-protobuf %_description

%check
%pyproject_verify_license %{upstream_license}
# there are no imports to check

%files -n python3-types-protobuf -f %{pyproject_files}
%doc README.md

%changelog
%autochangelog
