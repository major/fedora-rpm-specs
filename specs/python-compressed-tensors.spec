# pytest is complicated, need real hw and network
%bcond_with check

Name:           python-compressed-tensors
Version:        0.20.1
Release:        %autorelease
Summary:        A safetensors extension to efficiently store sparse quantized tensors on disk
License:        Apache-2.0
URL:            https://github.com/vllm-project/compressed-tensors
Source:         %{url}/archive/refs/tags/%{version}.tar.gz

BuildArch:      noarch
# compressed-tensors is a noarch package that should only be built/installable on
# arches that are supported by PyTorch
%if %{undefined pytorch_arches}
%global pytorch_arches %{x86_64} %{arm64} noarch
%endif
ExclusiveArch:  %{pytorch_arches}

BuildRequires:  python3-devel
%if %{with check}
BuildRequires:  python3dist(accelerate)
BuildRequires:  python3dist(datasets)
BuildRequires:  python3dist(nbconvert)
BuildRequires:  python3dist(pytest)
BuildRequires:  python3dist(safetensors)
BuildRequires:  python3dist(tokenizers)
%endif

%global _description %{expand:
The compressed-tensors library extends the safetensors format, providing a
versatile and efficient way to store and manage compressed tensor data. This
library supports various compression schemes, making it a unified format for
handling models compressed with algorithms like GPTQ, AWQ, SmoothQuant, and
SparseGPT, across formats like INT8, FP8, NVFP4, MXFP4, MXFP8, and more.
}

%description %_description

%package -n     python3-compressed-tensors
Summary:        A safetensors extension to efficiently store sparse quantized tensors on disk

%description -n python3-compressed-tensors %_description

%prep
%autosetup -p1 -n compressed-tensors-%{version}
# allow fedora's newer setuptools version
sed -i 's/setuptools_scm==8.2.0/setuptools_scm>=8.2.0/' pyproject.toml

%generate_buildrequires
# compensate for building from a tarball over git repo
export SETUPTOOLS_SCM_PRETEND_VERSION_FOR_COMPRESSED_TENSORS=%{version}
%pyproject_buildrequires

%build
export SETUPTOOLS_SCM_PRETEND_VERSION_FOR_COMPRESSED_TENSORS=%{version}
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files -l compressed_tensors

%check
%pyproject_check_import
%if %{with check}
%pytest
%endif

%files -n python3-compressed-tensors -f %{pyproject_files}
%doc README.md

%changelog
%autochangelog
