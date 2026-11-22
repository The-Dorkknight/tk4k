cmake_minimum_required(VERSION 3.26)
project(tk4k LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)
if(NOT CMAKE_BUILD_TYPE)
  set(CMAKE_BUILD_TYPE Release)
endif()

find_package(Python 3.9 COMPONENTS Interpreter Development.Module Development.SABIModule REQUIRED)
execute_process(
  COMMAND "${Python_EXECUTABLE}" -m nanobind --cmake_dir
  OUTPUT_STRIP_TRAILING_WHITESPACE OUTPUT_VARIABLE NB_DIR)
list(APPEND CMAKE_PREFIX_PATH "${NB_DIR}")
find_package(nanobind CONFIG REQUIRED)

# ---- SDL3 (static, fetched at build time so the repo and zip stay small) ----
option(TK4K_LEAN_SDL "Turn off SDL parts TK 4K does not use (audio, camera, joystick...)" ON)
set(TK4K_SDL_DIR "" CACHE PATH "Local SDL source folder (offline builds). Empty = download release-3.4.8")
set(SDL_SHARED OFF CACHE BOOL "" FORCE)
set(SDL_STATIC ON CACHE BOOL "" FORCE)
set(SDL_TESTS OFF CACHE BOOL "" FORCE)
set(SDL_EXAMPLES OFF CACHE BOOL "" FORCE)
set(SDL_INSTALL OFF CACHE BOOL "" FORCE)
if(TK4K_LEAN_SDL)
  foreach(opt SDL_AUDIO SDL_CAMERA SDL_HAPTIC SDL_SENSOR SDL_JOYSTICK SDL_GPU SDL_VULKAN)
    set(${opt} OFF CACHE BOOL "" FORCE)
  endforeach()
endif()
# Sandbox/CI without every X11/Wayland dev package: -DTK4K_MINIMAL_PLATFORM=ON
option(TK4K_MINIMAL_PLATFORM "Skip optional X11/Wayland/DBus extras (dev sandbox only)" OFF)
if(TK4K_MINIMAL_PLATFORM)
  foreach(opt SDL_WAYLAND SDL_KMSDRM SDL_X11_XCURSOR SDL_X11_XINPUT SDL_X11_XRANDR SDL_X11_XFIXES
              SDL_X11_XSCRNSAVER SDL_X11_XSHAPE SDL_X11_XDBE SDL_X11_XTEST SDL_PIPEWIRE
              SDL_PULSEAUDIO SDL_ALSA SDL_DBUS SDL_IBUS SDL_LIBUDEV)
    set(${opt} OFF CACHE BOOL "" FORCE)
  endforeach()
endif()

include(FetchContent)
if(TK4K_SDL_DIR)
  FetchContent_Declare(SDL3 SOURCE_DIR "${TK4K_SDL_DIR}")
else()
  FetchContent_Declare(SDL3
    URL https://github.com/libsdl-org/SDL/archive/refs/tags/release-3.4.8.tar.gz)
endif()
FetchContent_MakeAvailable(SDL3)

# ---- Dear ImGui (vendored, trimmed) ----
set(IMGUI third_party/imgui)
add_library(imgui STATIC
  ${IMGUI}/imgui.cpp ${IMGUI}/imgui_draw.cpp ${IMGUI}/imgui_tables.cpp ${IMGUI}/imgui_widgets.cpp
  ${IMGUI}/misc/cpp/imgui_stdlib.cpp
  ${IMGUI}/backends/imgui_impl_sdl3.cpp ${IMGUI}/backends/imgui_impl_sdlrenderer3.cpp)
target_include_directories(imgui PUBLIC ${IMGUI} ${IMGUI}/backends ${IMGUI}/misc/cpp)
target_compile_definitions(imgui PUBLIC IMGUI_DISABLE_DEMO_WINDOWS IMGUI_DISABLE_DEBUG_TOOLS NDEBUG)
target_link_libraries(imgui PUBLIC SDL3::SDL3-static)
if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang")
  target_compile_options(imgui PRIVATE -O2 -ffunction-sections -fdata-sections)
endif()

# ---- The Python extension ----
nanobind_add_module(_core STABLE_ABI NB_STATIC core/core.cpp)
target_link_libraries(_core PRIVATE imgui)
if(CMAKE_CXX_COMPILER_ID MATCHES "GNU|Clang" AND NOT APPLE)
  target_link_options(_core PRIVATE -Wl,--gc-sections)
endif()
install(TARGETS _core LIBRARY DESTINATION tk4k)
