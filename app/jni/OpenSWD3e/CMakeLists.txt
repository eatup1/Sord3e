# OpenSWD3e 核心 → Android 的 libmain.so
cmake_minimum_required(VERSION 3.16)

set(SWD3E_ROOT ${CMAKE_CURRENT_SOURCE_DIR})

if(NOT DEFINED OPENSWD3E_ROOT)
    set(OPENSWD3E_ROOT ${SWD3E_ROOT})
endif()

file(GLOB_RECURSE SWD3E_SOURCES CONFIGURE_DEPENDS
    "${OPENSWD3E_ROOT}/src/*.cpp"
    "${OPENSWD3E_ROOT}/src/*.c")
# DirectX / Win32 专有的桌面实现，Android 不编入
list(FILTER SWD3E_SOURCES EXCLUDE REGEX "_win\\.c(pp)?$")
# 单元测试目录（若外部根带有）
list(FILTER SWD3E_SOURCES EXCLUDE REGEX "/tests/")

# ---- 生成 build_options.h（上游用 configure_file；仓库只提供 .in 模板）----
set(SWD3_DIAGNOSTICS false)
configure_file(
    "${OPENSWD3E_ROOT}/src/core/build_options.h.in"
    "${CMAKE_CURRENT_BINARY_DIR}/generated/core/build_options.h"
    @ONLY)

# ---- 主程序共享库 ----
add_library(main SHARED ${SWD3E_SOURCES})

target_compile_features(main PRIVATE cxx_std_20)

# 禁用 toml++ 异常：TOML_EXCEPTIONS=0 时 toml::parse 返回 parse_result（带 error()/table()）
target_compile_definitions(main PRIVATE TOML_EXCEPTIONS=0)

# ---- 头文件搜索路径 ----
target_include_directories(main PRIVATE
    "${OPENSWD3E_ROOT}/src"
    "${CMAKE_CURRENT_BINARY_DIR}/generated"
    "${SWD3E_ROOT}/third_party/tomlplusplus")

# ↓↓↓ 自动定位 FFmpeg 头：就在这段下面 ↓↓↓
# CI apt 装的 FFmpeg 开发头在 host /usr/include 下，NDK clang 的 --sysroot 不搜 host 路径，显式定位补入
find_path(FFMPEG_AVCODEC_DIR NAMES libavcodec/avcodec.h
    PATHS /usr/include /usr/include/x86_64-linux-gnu /usr/local/include)
if(FFMPEG_AVCODEC_DIR)
    target_include_directories(main PRIVATE "${FFMPEG_AVCODEC_DIR}")
endif()

# ARM 无 SSE2：去掉上游 -msse2/-mfpmath=sse，只保留浮点无收缩与严格别名
target_compile_options(main PRIVATE -ffp-contract=off -fno-strict-aliasing)

# ---- SDL3 链接（SDL3 target 由顶层 jni/CMakeLists.txt 提供）----
if(TARGET SDL3::SDL3-static)
    target_link_libraries(main PRIVATE SDL3::SDL3-static)
elseif(TARGET SDL3::SDL3)
    target_link_libraries(main PRIVATE SDL3::SDL3)
else()
    message(FATAL_ERROR
        "SDL3 target 未提供。请确认 SDL3 源码已 clone 到 app/jni/SDL 并被顶层 add_subdirectory。")
endif()

# ---- Android 系统库 ----
target_link_libraries(main PRIVATE log android m)

# 阶段一不链 FFmpeg：忽略 arm64 上找不到的 FFmpeg 第三方函数符号（运行期不走到解码/播片）
target_link_options(main PRIVATE "-Wl,--unresolved-symbols=ignore-all")
