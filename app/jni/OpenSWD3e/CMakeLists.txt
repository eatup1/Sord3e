# OpenSWD3e 核心 → Android 的 libmain.so
cmake_minimum_required(VERSION 3.16)

set(SWD3E_ROOT ${CMAKE_CURRENT_SOURCE_DIR})

if(NOT DEFINED OPENSWD3E_ROOT)
    set(OPENSWD3E_ROOT ${SWD3E_ROOT})
endif()

file(GLOB_RECURSE SWD3E_SOURCES CONFIGURE_DEPENDS
    "${OPENSWD3E_ROOT}/src/*.cpp"
    "${OPENSWD3E_ROOT}/src/*.c")
list(FILTER SWD3E_SOURCES EXCLUDE REGEX "_win\\.c(pp)?$")
list(FILTER SWD3E_SOURCES EXCLUDE REGEX "/tests/")
# 阶段一不接 FFmpeg：音频/视频解码源文件暂不编入（头文件干净，调用点编译期通过）
list(FILTER SWD3E_SOURCES EXCLUDE REGEX "platform/audio_decoder\\.cpp$")
list(FILTER SWD3E_SOURCES EXCLUDE REGEX "platform/media_decoder\\.cpp$")


# 生成 build_options.h（上游用 configure_file；仓库只提供 .in 模板）
set(SWD3_DIAGNOSTICS false)
configure_file(
    "${OPENSWD3E_ROOT}/src/core/build_options.h.in"
    "${CMAKE_CURRENT_BINARY_DIR}/generated/core/build_options.h"
    @ONLY)

# ---- 主程序共享库 ----
add_library(main SHARED ${SWD3E_SOURCES})

target_compile_features(main PRIVATE cxx_std_20)
target_compile_definitions(main PRIVATE TOML_EXCEPTIONS=0)

target_include_directories(main PRIVATE
    "${OPENSWD3E_ROOT}/src"
    "${CMAKE_CURRENT_BINARY_DIR}/generated"
    "${SWD3E_ROOT}/third_party/tomlplusplus")

target_compile_options(main PRIVATE -ffp-contract=off -fno-strict-aliasing)

# ---- SDL3 链接 ----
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
