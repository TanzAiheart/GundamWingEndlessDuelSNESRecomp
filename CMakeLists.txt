cmake_minimum_required(VERSION 3.20)
project(GundamWingEndlessDuelSNESRecomp LANGUAGES C CXX)
set(SNESRECOMP_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/snesrecomp" CACHE PATH "Engine checkout")
set(RECOMP_UI_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/recomp-ui" CACHE PATH "Shared UI checkout")
if(ANDROID)
    include("${SNESRECOMP_ROOT}/cmake/SnesAndroidDependencies.cmake")
    set(SNESRECOMP_SDL_BACKEND SDL2 CACHE STRING "" FORCE)
    set(SNESRECOMP_HD_GPU OFF CACHE BOOL "Portable Android presenter" FORCE)
endif()
include("${SNESRECOMP_ROOT}/cmake/SnesGame.cmake")
snesrecomp_add_game(GundamWingEndlessDuelSNESRecomp TIER2
    SOURCES src/main.c src/game_rtl.c src/gwed_display.c src/gwed_ws_patch.c
        src/gwed_host_policy.c src/gwed_host_diagnostics.c src/translation_mod.c src/widescreen_mod.c
        src/flashguard_mod.c src/diagnostics_mod.c src/gen_stubs.c
    IDENTITY_SOURCES src/game_rtl.c src/diagnostics_mod.c src/gwed_host_policy.c)

if(ANDROID)
    target_link_libraries(GundamWingEndlessDuelSNESRecomp PRIVATE GLESv2 EGL)
    target_link_options(GundamWingEndlessDuelSNESRecomp PRIVATE "-Wl,-z,max-page-size=16384")
endif()

option(GWED_STATE_TESTS "Build existing real-ROM state continuity fixture" OFF)
if(GWED_STATE_TESTS)
    include("${SNESRECOMP_ROOT}/cmake/SnesFixture.cmake")
    snesrecomp_add_fixture(gwed_state_tests GundamWingEndlessDuelSNESRecomp
        EXCLUDE src/main.c SOURCES tests/gwed_state_runtime.c)
endif()
