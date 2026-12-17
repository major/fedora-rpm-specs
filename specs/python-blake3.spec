Name:           python-blake3
Version:        1.0.12
Release:        %autorelease
Summary:        Python bindings for the BLAKE3 cryptographic hash function
License:        Apache-2.0
# From the LICENSE file
# This work is released into the public domain with CC0 1.0. Alternatively, it is
# licensed under the Apache License 2.0.
# We are picking Apache-2.0
URL:            https://github.com/oconnor663/blake3-py
Source:         %{url}/archive/refs/tags/%{version}.tar.gz

# https://github.com/BLAKE3-team/BLAKE3/issues/611
# avx512 crashes on x86
ExcludeArch: %{ix86}

BuildSystem:    pyproject
BuildOption(prep): -n blake3-py-%{version}
BuildOption(install): --assert-license blake3

BuildRequires:  cargo-rpm-macros
BuildRequires:  python3dist(numpy)
BuildRequires:  python3dist(pytest)

%global _description %{expand:
Python bindings for the official Rust implementation of BLAKE3, based on
PyO3. These bindings expose all the features of BLAKE3, including extendable
output, keying, and multithreading. The basic API matches that of Python's
standard hashlib module.
}

%description %_description

%package -n     python3-blake3
Summary:        Python bindings for the BLAKE3 cryptographic hash function
License:        %{shrink:
    Apache-2.0
    AND (Apache-2.0 OR Apache-2.0 WITH LLVM-exception)
    AND (MIT OR Apache-2.0)
    AND (MIT-0 OR Apache-2.0) }
# Main project is LICENSE, Apache-2.0
# Then LICENSE.dependencies, the rest of them

%description -n python3-blake3 %_description

%prep -a

# no bundling of blake3
rm -rf c_impl

%cargo_prep

%generate_buildrequires -p
%cargo_generate_buildrequires -a -t

%build -p
%cargo_license_summary
%{cargo_license} > LICENSE.dependencies

%check -a
%pytest

%files -n python3-blake3 -f %{pyproject_files}
%doc README.md

%changelog
%autochangelog
