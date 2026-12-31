%bcond check 0
%bcond debug 0
%bcond dl_backend 1
%bcond vulkan 1
%ifarch x86_64
%bcond rocm 1
%else
%bcond rocm 0
%endif

# run the test suite at build time
# build the test binaries only when the test suite runs
%if %{with check}
%global build_test ON
%else
%global build_test OFF
%endif

%if %{with debug}
%global build_type DEBUG
%else
%global build_type RelWithDebInfo
%endif

# use dispatch, dl feature to dynamically pick backend
%if %{with dl_backend}
%global build_dl ON
%global ggml_backend_dir %{_libdir}/llama.cpp
%else
%global build_dl OFF
%endif

%if %{with rocm}
%global build_hip ON
%else
%global build_hip OFF
%endif
# gfx1250 has a problem
# ggml/src/ggml-cuda/template-instances/../common.cuh:759:18: error:
#   instruction not supported on this GPU (gfx1250): v_dot2_f32_f16
#  759 |     asm volatile("v_dot2_f32_f16 %0, %1, %2, %0" : "+v"(acc) : "v"(v), "v"(u));
#
# need our own gpu list, without gfx1250
# gfx10-3-generic fails on gfx1036 ollama running qwen4
# replace gfx10-3-generic with individual gfx's
%global rocm_gpu_list "gfx9-generic;gfx942;gfx950;gfx10-1-generic;gfx1030;gfx1031;gfx1032;gfx1033;gfx1034;gfx1035;gfx1036;gfx1100;gfx1101;gfx1102;gfx1103;gfx1150;gfx1151;gfx1152;gfx1153;gfx1170;gfx1171;gfx1200;gfx1201"
%global _rocm_gpu_list "gfx1100"

%if %{with vulkan}
%global build_vulkan ON
%else
%global build_vulkan OFF
%endif

Name:           llama-cpp
Summary:        Port of Facebook's LLaMA model in C/C++


# Licensecheck reports
#
# *No copyright* The Unlicense
# ----------------------------
# common/base64.hpp
# common/stb_image.h
# These are public domain
#
# MIT License
# -----------
# LICENSE
# ...
# This is the main license

License:        MIT AND Apache-2.0 AND LicenseRef-Fedora-Public-Domain
Version:        b13665
Release:        %autorelease

URL:            https://github.com/ggml-org/llama.cpp
Source0:        %{url}/archive/%{version}.tar.gz#/llama.cpp-%{version}.tar.gz

# HIP: build gfx9-generic as GCN5 (fixes permlanex16 build error)
Patch0:		hip-gfx9-generic.patch
# Vulkan: link system shaderc/SPIRV-Tools instead of downloading them
Patch1:		vulkan-system-shaderc.patch

ExclusiveArch:  x86_64 aarch64

BuildRequires:  cmake
BuildRequires:  curl
BuildRequires:  git
BuildRequires:  wget
BuildRequires:  xxd
BuildRequires:  langpacks-en
# above are packages in .github/workflows/server.yml
BuildRequires:  libcurl-devel
BuildRequires:  gcc-c++

%if %{with check}
BuildRequires:  python3-devel
BuildRequires:  python3dist(jinja2)
BuildRequires:  python3dist(numpy)
BuildRequires:  python3dist(safetensors)
BuildRequires:  python3dist(torch)
BuildRequires:  python3dist(transformers)
%endif

%if %{with rocm}
BuildRequires:  hipblas-devel
BuildRequires:  rccl-devel
BuildRequires:  rocblas-devel
BuildRequires:  rocm-comgr-devel
BuildRequires:  rocm-hip-devel
BuildRequires:  rocm-runtime-devel
BuildRequires:  rocm-rpm-macros
BuildRequires:  rocminfo
%endif

%if %{with vulkan}
BuildRequires:  pkgconfig(shaderc)
BuildRequires:  pkgconfig(SPIRV-Tools-shared)
BuildRequires:  spirv-headers-devel
BuildRequires:  vulkan-loader-devel
%endif

Requires:       %{name}-base%{?_isa} = %{version}-%{release}
%if %{with rocm}
Requires:       %{name}-rocm%{?_isa} = %{version}-%{release}
%endif
%if %{with vulkan}
Requires:       %{name}-vulkan%{?_isa} = %{version}-%{release}
%endif

%package base
Summary:        Base runtime for llama-cpp
Requires:       curl
Recommends:     numactl

%description base
Core runtime libraries and tools for llama-cpp.

%if %{with rocm}
%package rocm
Summary:        ROCm (HIP) backend for llama-cpp
Requires:       hipblas
Requires:       rccl
Requires:       rocblas

%description rocm
ROCm backend shared library for llama-cpp.
%endif

%if %{with vulkan}
%package vulkan
Summary:        Vulkan backend for llama-cpp

%description vulkan
Vulkan backend shared library for llama-cpp.
%endif

%description
The main goal of llama.cpp is to run the LLaMA model using 4-bit
integer quantization on a MacBook

* Plain C/C++ implementation without dependencies
* Apple silicon first-class citizen - optimized via ARM NEON, Accelerate
  and Metal frameworks
* AVX, AVX2 and AVX512 support for x86 architectures
* Mixed F16 / F32 precision
* 2-bit, 3-bit, 4-bit, 5-bit, 6-bit and 8-bit integer quantization support
* CUDA, Metal and OpenCL GPU backend support

The original implementation of llama.cpp was hacked in an evening.
Since then, the project has improved significantly thanks to many
contributions. This project is mainly for educational purposes and
serves as the main playground for developing new features for the
ggml library.

%package devel
Summary:        Port of Facebook's LLaMA model in C/C++
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
The main goal of llama.cpp is to run the LLaMA model using 4-bit
integer quantization on a MacBook

* Plain C/C++ implementation without dependencies
* Apple silicon first-class citizen - optimized via ARM NEON, Accelerate
  and Metal frameworks
* AVX, AVX2 and AVX512 support for x86 architectures
* Mixed F16 / F32 precision
* 2-bit, 3-bit, 4-bit, 5-bit, 6-bit and 8-bit integer quantization support
* CUDA, Metal and OpenCL GPU backend support

The original implementation of llama.cpp was hacked in an evening.
Since then, the project has improved significantly thanks to many
contributions. This project is mainly for educational purposes and
serves as the main playground for developing new features for the
ggml library.

%prep
%autosetup -p1 -n llama.cpp-%{version}

# gcc 15 include cstdint
sed -i '/#include <vector.*/a#include <cstdint>' src/llama-mmap.h
 
# prebuilt web ui
rm -rf ui/apps/chat/dist
# git cruft
find . -name '.gitignore' -exec rm -rf {} \;

# Some lib*-impl's do not have so versions, so make them static
sed -i -e 's@add_library(${TARGET} @add_library(${TARGET} STATIC @' tools/batched-bench/CMakeLists.txt
sed -i -e 's@add_library(${TARGET} @add_library(${TARGET} STATIC @' tools/llama-bench/CMakeLists.txt
sed -i -e 's@add_library(${TARGET} @add_library(${TARGET} STATIC @' tools/cli/CMakeLists.txt
sed -i -e 's@add_library(${TARGET} @add_library(${TARGET} STATIC @' tools/completion/CMakeLists.txt
sed -i -e 's@add_library(${TARGET} @add_library(${TARGET} STATIC @' tools/fit-params/CMakeLists.txt
sed -i -e 's@add_library(${TARGET} @add_library(${TARGET} STATIC @' tools/perplexity/CMakeLists.txt
sed -i -e 's@add_library(${TARGET} @add_library(${TARGET} STATIC @' tools/quantize/CMakeLists.txt
sed -i -e 's@add_library(${TARGET}@add_library(${TARGET} STATIC @' tools/server/CMakeLists.txt

%build

%cmake \
    -DCMAKE_BUILD_TYPE=%{build_type} \
    -DCMAKE_HIP_FLAGS="--offload-compress" \
    -DCMAKE_HIP_FLAGS_DEBUG="-O0 -g -Xarch_device -O3 -Xarch_device -g0" \
    -DCMAKE_HIP_FLAGS_RELWITHDEBINFO="-O2 -g -DNDEBUG -Xarch_device -O3 -Xarch_device -g0" \
    -DCMAKE_INSTALL_LIBDIR=%{_lib} \
    -DCMAKE_SKIP_RPATH=ON \
    -DGGML_AMX_TILE=%{build_dl} \
    -DGGML_AMX_INT8=%{build_dl} \
    -DGGML_AMX_BF16=%{build_dl} \
    -DGGML_AVX=%{build_dl} \
    -DGGML_AVX_VNNI=%{build_dl} \
    -DGGML_AVX2=%{build_dl} \
    -DGGML_AVX512=%{build_dl} \
    -DGGML_AVX512_BF16=%{build_dl} \
    -DGGML_AVX512_VBMI=%{build_dl} \
    -DGGML_AVX512_VNNI=%{build_dl} \
    -DGGML_BACKEND_DIR=%{?ggml_backend_dir} \
    -DGGML_BACKEND_DL=%{build_dl} \
    -DGGML_CPU_ALL_VARIANTS=%{build_dl} \
    -DGGML_BMI2=%{build_dl} \
    -DGGML_F16C=%{build_dl} \
    -DGGML_FMA=%{build_dl} \
    -DGGML_HIP=%{build_hip} \
    -DGGML_HIP_RCCL=%{build_hip} \
    -DGGML_OPENMP=OFF \
    -DGGML_VULKAN=%{build_vulkan} \
    -DGGML_VULKAN_SHADERC_SYSTEM=ON \
    -DGPU_TARGETS=%{rocm_gpu_list} \
    -DLLAMA_BUILD_EXAMPLES=OFF \
    -DLLAMA_BUILD_IS_DEV=OFF \
    -DLLAMA_BUILD_TESTS=%{build_test} \
    -DLLAMA_BUILD_UI=OFF \
    -DLLAMA_CONNECT=OFF \
    -DLLAMA_USE_PREBUILT_UI=OFF

%cmake_build

%install
%cmake_install

# Static libraries are used in build, do not package them
rm -rf %{buildroot}%{_libdir}/lib*.a

# check is transitory: the test binaries are for ctest only
rm -rf %{buildroot}%{_bindir}/test-*

%if %{with check}
%check
%ctest
%endif

%files
%license LICENSE
%doc README.md

%files base
%{_libdir}/libllama.so.*
%{_libdir}/libllama-common.so.*
%{_libdir}/libmtmd.so.*
%{_libdir}/libggml.so.*
%{_libdir}/libggml-base.so.*
%{_bindir}/llama
%{_bindir}/llama-batched-bench
%{_bindir}/llama-bench
%{_bindir}/llama-cli
%{_bindir}/llama-completion
%{_bindir}/llama-fit-params
%{_bindir}/llama-gguf-split
%{_bindir}/llama-imatrix
%{_bindir}/llama-mtmd-cli
%{_bindir}/llama-perplexity
%{_bindir}/llama-quantize
%{_bindir}/llama-results
%{_bindir}/llama-server
%{_bindir}/llama-tokenize
%{_bindir}/llama-tts
%if %{with dl_backend}
%dir %{_libdir}/llama.cpp
%{_libdir}/llama.cpp/libggml-cpu-*.so
%else
%{_bindir}/llama-cvector-generator
%{_bindir}/llama-export-lora
%{_libdir}/libggml-cpu.so.*
%endif

%if %{with rocm}
%files rocm
%if %{with dl_backend}
%{_libdir}/llama.cpp/libggml-hip.so
%else
%{_libdir}/libggml-hip.so.*
%endif
%endif

%if %{with vulkan}
%files vulkan
%if %{with dl_backend}
%{_libdir}/llama.cpp/libggml-vulkan.so
%else
%{_libdir}/libggml-vulkan.so.*
%endif
%endif

%files devel
%dir %{_libdir}/cmake/llama
%dir %{_libdir}/cmake/ggml
%{_includedir}/gguf.h
%{_includedir}/ggml*.h
%{_includedir}/llama*.h
%{_includedir}/mtmd*.h
%{_libdir}/libllama.so
%{_libdir}/libllama-common.so
%{_libdir}/libmtmd.so
%{_libdir}/libggml.so
%{_libdir}/libggml-base.so
%{_libdir}/cmake/llama/*.cmake
%{_libdir}/cmake/ggml/*.cmake
%{_libdir}/pkgconfig/llama.pc
%if %{without dl_backend}
%{_libdir}/libggml-cpu.so
%if %{with rocm}
%{_libdir}/libggml-hip.so
%endif
%if %{with vulkan}
%{_libdir}/libggml-vulkan.so
%endif
%endif

%changelog
%autochangelog
