// TK 4K core: SDL3 window + Dear ImGui drawing, exposed to Python with nanobind.
// Design rules:
//   * Block inside SDL_WaitEventTimeout when nothing is happening (idle CPU ~ 0%).
//   * Draw a frame only after input / a wake-up request / a resize (plus one settle frame).
//   * Use SDL_Renderer so the GPU is used when there is one and a software renderer otherwise.
//   * Never require OpenGL, Vulkan or any system toolkit.
#include <nanobind/nanobind.h>
#include <nanobind/stl/string.h>
#include <nanobind/stl/tuple.h>
#include <nanobind/stl/vector.h>

#include <SDL3/SDL.h>
#include <algorithm>
#include <atomic>
#include <cstdio>
#include <cmath>
#include <cstdlib>
#include <cstring>
#include <memory>
#include <map>
#include <string>
#include <vector>

#include "imgui.h"
#include "imgui_impl_sdl3.h"
#include "imgui_impl_sdlrenderer3.h"
#include "imgui_stdlib.h"
#include "imgui_internal.h"  // GetInputTextState: reload a focused box changed from code

namespace nb = nanobind;

namespace {

struct State {
  SDL_Window* win = nullptr;
  SDL_Renderer* ren = nullptr;
  ImGuiContext* ctx = nullptr;
  bool ready = false;
  bool quit = false;
  std::atomic<int> dirty{0};  // frames requested from outside the event loop (any thread)
  int frames_pending = 0;
  unsigned long long frames = 0;
  Uint32 wake_event = 0;
  float scale = 1.0f;       // UI scale (display content scale)
  float clear[4] = {0.1f, 0.1f, 0.1f, 1.0f};
  ImVec4 accent{0.2f, 0.5f, 1.0f, 1.0f}, accent_hover{0.3f, 0.6f, 1.0f, 1.0f},
      accent_active{0.1f, 0.4f, 0.9f, 1.0f}, on_accent{1, 1, 1, 1};
  bool capture = false;
  std::vector<unsigned char> cap;
  int cap_w = 0, cap_h = 0;
  ImVec2 last_min{0, 0}, last_size{0, 0};
  std::string renderer_name;
  std::string video_driver;
};
State G;

ImVec4 rgb(int c, float a = 1.0f) {
  return ImVec4(((c >> 16) & 255) / 255.0f, ((c >> 8) & 255) / 255.0f, (c & 255) / 255.0f, a);
}

void process_event(SDL_Event& e) {
  if (e.type == G.wake_event) return;  // the dirty counter was already set by wake()
  ImGui_ImplSDL3_ProcessEvent(&e);
  switch (e.type) {
    case SDL_EVENT_QUIT:
      G.quit = true;
      break;
    case SDL_EVENT_WINDOW_CLOSE_REQUESTED:
      if (G.win && e.window.windowID == SDL_GetWindowID(G.win)) G.quit = true;
      break;
    default:
      break;
  }
  G.frames_pending = 2;  // one extra frame so hover/active states settle
}

void render_frame(nb::object& draw) {
  ImGui_ImplSDLRenderer3_NewFrame();
  ImGui_ImplSDL3_NewFrame();
  ImGui::NewFrame();
  std::unique_ptr<nb::python_error> err;
  try {
    draw();
  } catch (nb::python_error& e) {
    err = std::make_unique<nb::python_error>(e);
  }
  ImGui::Render();
  ImGuiIO& io = ImGui::GetIO();
  SDL_SetRenderScale(G.ren, io.DisplayFramebufferScale.x, io.DisplayFramebufferScale.y);
  SDL_SetRenderDrawColorFloat(G.ren, G.clear[0], G.clear[1], G.clear[2], G.clear[3]);
  SDL_RenderClear(G.ren);
  ImGui_ImplSDLRenderer3_RenderDrawData(ImGui::GetDrawData(), G.ren);
  if (G.capture) {
    SDL_Surface* s = SDL_RenderReadPixels(G.ren, nullptr);
    if (s) {
      SDL_Surface* c = SDL_ConvertSurface(s, SDL_PIXELFORMAT_RGBA32);
      if (c) {
        G.cap_w = c->w;
        G.cap_h = c->h;
        G.cap.resize((size_t)c->w * c->h * 4);
        for (int y = 0; y < c->h; ++y)
          std::memcpy(&G.cap[(size_t)y * c->w * 4], (unsigned char*)c->pixels + (size_t)y * c->pitch,
                      (size_t)c->w * 4);
        SDL_DestroySurface(c);
      }
      SDL_DestroySurface(s);
    }
  }
  SDL_RenderPresent(G.ren);
  G.frames++;
  if (err) throw std::move(*err);
}

bool minimized() { return G.win && (SDL_GetWindowFlags(G.win) & SDL_WINDOW_MINIMIZED); }

// ---------------------------------------------------------------- lifecycle
std::string init(const std::string& title, int w, int h, bool resizable) {
  if (G.ready) return G.renderer_name;
  const char* forced = std::getenv("TK4K_RENDERER");  // "software" forces the CPU renderer
  if (forced && *forced) SDL_SetHint(SDL_HINT_RENDER_DRIVER, forced);
  if (!SDL_Init(SDL_INIT_VIDEO))
    throw std::runtime_error(std::string("SDL could not start video: ") + SDL_GetError());
  G.wake_event = SDL_RegisterEvents(1);

  float sc = 1.0f;
#ifndef __APPLE__  // macOS already works in points; elsewhere follow the display scale
  sc = SDL_GetDisplayContentScale(SDL_GetPrimaryDisplay());
  if (!(sc > 0.5f)) sc = 1.0f;
#endif
  G.scale = sc;
  SDL_WindowFlags fl = SDL_WINDOW_HIGH_PIXEL_DENSITY | (resizable ? SDL_WINDOW_RESIZABLE : 0);
  G.win = SDL_CreateWindow(title.c_str(), (int)(w * sc), (int)(h * sc), fl);
  if (!G.win) throw std::runtime_error(std::string("Could not open a window: ") + SDL_GetError());
  G.ren = SDL_CreateRenderer(G.win, nullptr);
  if (!G.ren) G.ren = SDL_CreateRenderer(G.win, SDL_SOFTWARE_RENDERER);  // last-resort CPU path
  if (!G.ren) throw std::runtime_error(std::string("No renderer available: ") + SDL_GetError());
  SDL_SetRenderVSync(G.ren, 1);
  G.renderer_name = SDL_GetRendererName(G.ren) ? SDL_GetRendererName(G.ren) : "?";
  G.video_driver = SDL_GetCurrentVideoDriver() ? SDL_GetCurrentVideoDriver() : "?";

  IMGUI_CHECKVERSION();
  G.ctx = ImGui::CreateContext();
  ImGuiIO& io = ImGui::GetIO();
  io.IniFilename = nullptr;
  io.LogFilename = nullptr;
  io.ConfigInputTextCursorBlink = false;  // a blinking caret would force redraws while idle
  io.ConfigFlags |= ImGuiConfigFlags_NavEnableKeyboard;
  ImGui_ImplSDL3_InitForSDLRenderer(G.win, G.ren);
  ImGui_ImplSDLRenderer3_Init(G.ren);
  SDL_StartTextInput(G.win);
  G.ready = true;
  G.frames_pending = 3;
  return G.renderer_name;
}

static std::vector<SDL_Texture*> g_tex{nullptr};
void shutdown() {
  if (!G.ready) return;
  for (auto*& t : g_tex) if (t) { SDL_DestroyTexture(t); t = nullptr; }
  ImGui_ImplSDLRenderer3_Shutdown();
  ImGui_ImplSDL3_Shutdown();
  ImGui::DestroyContext(G.ctx);
  SDL_DestroyRenderer(G.ren);
  SDL_DestroyWindow(G.win);
  SDL_Quit();
  G.win = nullptr;
  G.ren = nullptr;
  G.ready = false;
  G.quit = false;
}

// Wait for something to happen (up to timeout_ms; <0 = forever), draw if needed.
// Returns False when the window was closed.
bool pump(nb::object draw, int timeout_ms) {
  if (!G.ready) return false;
  SDL_Event e;
  bool need_wait = G.dirty.load() == 0 && G.frames_pending == 0;
  if (minimized()) {  // nothing to draw; just sleep until an event
    need_wait = true;
    G.frames_pending = 0;
  }
  if (need_wait) {
    nb::gil_scoped_release release;  // let Python threads (workers, heartbeats) run while we sleep
    if (SDL_WaitEventTimeout(&e, timeout_ms)) process_event(e);
  }
  while (SDL_PollEvent(&e)) process_event(e);
  G.frames_pending = std::max(G.frames_pending, G.dirty.exchange(0));
  if (G.frames_pending > 0 && !minimized()) {
    G.frames_pending--;
    render_frame(draw);
  }
  return !G.quit;
}

// Draw n frames right now without waiting (tests, screenshots).
void step(nb::object draw, int n, bool capture) {
  SDL_Event e;
  while (SDL_PollEvent(&e)) process_event(e);
  for (int i = 0; i < n; ++i) {
    G.capture = capture && i == n - 1;
    render_frame(draw);
  }
  G.capture = false;
  G.dirty = 0;
  G.frames_pending = 0;
}

void wake(int frames) {  // safe from any thread. 2 frames lets hover/layout settle; 1 is enough for animation
  int cur = G.dirty.load();
  while (cur < frames && !G.dirty.compare_exchange_weak(cur, frames)) {}
  if (G.wake_event) {
    SDL_Event e;
    SDL_zero(e);
    e.type = G.wake_event;
    SDL_PushEvent(&e);
  }
}

void request_quit() { G.quit = true; wake(2); }

// ---------------------------------------------------------------- window
std::tuple<float, float> window_size() {
  ImGuiIO& io = ImGui::GetIO();
  return {io.DisplaySize.x, io.DisplaySize.y};
}
void set_title(const std::string& t) { if (G.win) SDL_SetWindowTitle(G.win, t.c_str()); }
void set_min_size(int w, int h) { if (G.win) SDL_SetWindowMinimumSize(G.win, (int)(w * G.scale), (int)(h * G.scale)); }

// ---------------------------------------------------------------- theme / fonts
void set_theme(std::vector<int> c, float rounding, float pad_x, float pad_y, float gap, bool dark) {
  // c: bg, surface, widget, hover, active, text, text_dim, accent, accent_hover, accent_active, border, on_accent
  if (c.size() < 12) throw std::runtime_error("theme needs 12 colours");
  ImGuiStyle fresh;
  fresh.WindowRounding = 0;
  fresh.FrameRounding = rounding;
  fresh.GrabRounding = rounding;
  fresh.PopupRounding = rounding;
  fresh.ScrollbarRounding = rounding;
  fresh.FrameBorderSize = 1;
  fresh.WindowBorderSize = 0;
  fresh.FramePadding = ImVec2(pad_x, pad_y);
  fresh.ItemSpacing = ImVec2(gap, gap);
  fresh.ItemInnerSpacing = ImVec2(gap * 0.75f, gap * 0.5f);
  fresh.WindowPadding = ImVec2(pad_x, pad_x);
  fresh.ScrollbarSize = 12;
  fresh.GrabMinSize = 14;
  fresh.CellPadding = ImVec2(gap, gap * 0.5f);
  fresh.ScaleAllSizes(G.scale);
  float fb = ImGui::GetStyle().FontSizeBase;
  ImGuiStyle& s = ImGui::GetStyle();
  s = fresh;
  s.FontSizeBase = fb > 0 ? fb : 16.0f;
  s.FontScaleDpi = G.scale;
  ImVec4* k = s.Colors;
  k[ImGuiCol_WindowBg] = rgb(c[0]);
  k[ImGuiCol_ChildBg] = rgb(c[0]);
  k[ImGuiCol_PopupBg] = rgb(c[1]);
  k[ImGuiCol_Border] = rgb(c[10]);
  k[ImGuiCol_BorderShadow] = ImVec4(0, 0, 0, 0);
  k[ImGuiCol_FrameBg] = rgb(c[2]);
  k[ImGuiCol_FrameBgHovered] = rgb(c[3]);
  k[ImGuiCol_FrameBgActive] = rgb(c[4]);
  k[ImGuiCol_Button] = rgb(c[2]);
  k[ImGuiCol_ButtonHovered] = rgb(c[3]);
  k[ImGuiCol_ButtonActive] = rgb(c[4]);
  k[ImGuiCol_Header] = rgb(c[2]);
  k[ImGuiCol_HeaderHovered] = rgb(c[3]);
  k[ImGuiCol_HeaderActive] = rgb(c[4]);
  k[ImGuiCol_Text] = rgb(c[5]);
  k[ImGuiCol_TextDisabled] = rgb(c[6]);
  k[ImGuiCol_TextSelectedBg] = rgb(c[7], 0.35f);
  k[ImGuiCol_CheckMark] = rgb(c[7]);
  k[ImGuiCol_SliderGrab] = rgb(c[7]);
  k[ImGuiCol_SliderGrabActive] = rgb(c[8]);
  k[ImGuiCol_PlotHistogram] = rgb(c[7]);
  k[ImGuiCol_ScrollbarBg] = rgb(c[0]);
  k[ImGuiCol_ScrollbarGrab] = rgb(c[3]);
  k[ImGuiCol_ScrollbarGrabHovered] = rgb(c[4]);
  k[ImGuiCol_ScrollbarGrabActive] = rgb(c[7]);
  k[ImGuiCol_Separator] = rgb(c[10]);
  k[ImGuiCol_NavCursor] = rgb(c[7]);
  k[ImGuiCol_MenuBarBg] = rgb(c[1]);
  k[ImGuiCol_TableHeaderBg] = rgb(c[2]);
  k[ImGuiCol_TableRowBg] = ImVec4(0, 0, 0, 0);
  k[ImGuiCol_TableRowBgAlt] = ImVec4(0, 0, 0, 0);
  k[ImGuiCol_Tab] = rgb(c[2]);
  k[ImGuiCol_TabHovered] = rgb(c[3]);
  k[ImGuiCol_TabSelected] = rgb(c[7]);
  k[ImGuiCol_TabSelectedOverline] = rgb(c[8]);
  k[ImGuiCol_TabDimmed] = rgb(c[2]);
  k[ImGuiCol_TabDimmedSelected] = rgb(c[4]);
  k[ImGuiCol_ModalWindowDimBg] = ImVec4(0, 0, 0, 0.35f);
  k[ImGuiCol_TableBorderLight] = rgb(c[10], 0.5f);
  k[ImGuiCol_TableBorderStrong] = rgb(c[10]);
  G.accent = rgb(c[7]);
  G.accent_hover = rgb(c[8]);
  G.accent_active = rgb(c[9]);
  G.on_accent = rgb(c[11]);
  G.clear[0] = ((c[0] >> 16) & 255) / 255.0f;
  G.clear[1] = ((c[0] >> 8) & 255) / 255.0f;
  G.clear[2] = (c[0] & 255) / 255.0f;
  (void)dark;
  G.frames_pending = std::max(G.frames_pending, 2);
}

bool set_font_memory(nb::bytes data, float size) {
  ImGuiIO& io = ImGui::GetIO();
  io.Fonts->Clear();
  ImFontConfig cfg;
  cfg.FontDataOwnedByAtlas = false;  // the Python side keeps the bytes alive
  ImFont* f = io.Fonts->AddFontFromMemoryTTF((void*)data.c_str(), (int)data.size(), 0.0f, &cfg);
  ImGui::GetStyle().FontSizeBase = size;
  G.frames_pending = std::max(G.frames_pending, 2);
  return f != nullptr;
}

// ---------------------------------------------------------------- widgets
void note_item() {
  G.last_min = ImGui::GetItemRectMin();
  G.last_size = ImGui::GetItemRectSize();
}
std::tuple<float, float, float, float> item_rect() {
  return {G.last_min.x, G.last_min.y, G.last_size.x, G.last_size.y};
}
bool item_hovered() { return ImGui::IsItemHovered(); }
bool item_active() { return ImGui::IsItemActive(); }
bool item_enter() {  // Enter pressed while the last item has focus
  // A single-line text box drops focus on Enter, so accept "active or just deactivated".
  return (ImGui::IsItemActive() || ImGui::IsItemDeactivated()) &&
         (ImGui::IsKeyPressed(ImGuiKey_Enter, false) || ImGui::IsKeyPressed(ImGuiKey_KeypadEnter, false));
}
bool system_dark() { return SDL_GetSystemTheme() == SDL_SYSTEM_THEME_DARK; }

bool begin_root(float pad_x, float pad_y) {
  ImGuiViewport* vp = ImGui::GetMainViewport();
  ImGui::SetNextWindowPos(vp->WorkPos);
  ImGui::SetNextWindowSize(vp->WorkSize);
  ImGui::PushStyleVar(ImGuiStyleVar_WindowPadding, ImVec2(pad_x * G.scale, pad_y * G.scale));
  bool r = ImGui::Begin("##root", nullptr,
                        ImGuiWindowFlags_NoTitleBar | ImGuiWindowFlags_NoResize | ImGuiWindowFlags_NoCollapse |
                            ImGuiWindowFlags_NoMove | ImGuiWindowFlags_NoSavedSettings |
                            ImGuiWindowFlags_NoBringToFrontOnFocus | ImGuiWindowFlags_NoNavFocus);
  ImGui::PopStyleVar();
  return r;
}
void end_root() { ImGui::End(); }

void text(const std::string& s, bool dim, bool align) {
  if (align) ImGui::AlignTextToFramePadding();  // line up with framed widgets beside it
  if (dim) ImGui::PushStyleColor(ImGuiCol_Text, ImGui::GetStyleColorVec4(ImGuiCol_TextDisabled));
  ImGui::TextUnformatted(s.c_str());
  if (dim) ImGui::PopStyleColor();
  note_item();
}
void text_wrapped(const std::string& s, bool dim) {
  if (dim) ImGui::PushStyleColor(ImGuiCol_Text, ImGui::GetStyleColorVec4(ImGuiCol_TextDisabled));
  ImGui::PushTextWrapPos(0.0f);
  ImGui::TextUnformatted(s.c_str());
  ImGui::PopTextWrapPos();
  if (dim) ImGui::PopStyleColor();
  note_item();
}
bool button(const std::string& label, float w, float h, bool primary) {
  if (primary) {
    ImGui::PushStyleColor(ImGuiCol_Button, G.accent);
    ImGui::PushStyleColor(ImGuiCol_ButtonHovered, G.accent_hover);
    ImGui::PushStyleColor(ImGuiCol_ButtonActive, G.accent_active);
    ImGui::PushStyleColor(ImGuiCol_Text, G.on_accent);
  }
  bool r = ImGui::Button(label.c_str(), ImVec2(w * G.scale, h * G.scale));
  if (primary) ImGui::PopStyleColor(4);
  note_item();
  return r;
}
std::tuple<bool, std::string> input_text(const std::string& id, const std::string& value,
                                         const std::string& hint, bool password, bool readonly,
                                         float width) {
  std::string v = value;
  ImGuiInputTextFlags f = ImGuiInputTextFlags_AutoSelectAll;
  if (password) f |= ImGuiInputTextFlags_Password;
  if (readonly) f |= ImGuiInputTextFlags_ReadOnly;
  ImGui::SetNextItemWidth(width < 0 ? -FLT_MIN : width * G.scale);
  bool ch = ImGui::InputTextWithHint(id.c_str(), hint.c_str(), &v, f);
  note_item();
  return {ch, v};
}
std::tuple<bool, bool> checkbox(const std::string& label, bool v) {
  bool ch = ImGui::Checkbox(label.c_str(), &v);
  note_item();
  return {ch, v};
}
std::tuple<bool, float> slider(const std::string& id, float v, float lo, float hi,
                               const std::string& fmt, float width) {
  ImGui::SetNextItemWidth(width < 0 ? -FLT_MIN : width * G.scale);
  bool ch = ImGui::SliderFloat(id.c_str(), &v, lo, hi, fmt.c_str());
  note_item();
  return {ch, v};
}
void progress(float frac, const std::string& overlay, float width, float height) {
  ImVec2 sz(width < 0 ? -FLT_MIN : width * G.scale, height * G.scale);
  ImGui::ProgressBar(frac, sz, overlay.empty() ? nullptr : overlay.c_str());
  note_item();
}
void separator() { ImGui::Separator(); }
void spacing() { ImGui::Spacing(); }
void same_line(float offset, float spacing_) {
  ImGui::SameLine(offset * G.scale, spacing_ < 0 ? -1.0f : spacing_ * G.scale);
}
void begin_group() { ImGui::BeginGroup(); }
void end_group() { ImGui::EndGroup(); note_item(); }
void push_id(const std::string& s) { ImGui::PushID(s.c_str()); }
void pop_id() { ImGui::PopID(); }
void push_spacing(float x, float y) {
  ImGui::PushStyleVar(ImGuiStyleVar_ItemSpacing, ImVec2(x * G.scale, y * G.scale));
}
void pop_spacing() { ImGui::PopStyleVar(); }
void begin_disabled(bool d) { ImGui::BeginDisabled(d); }
void end_disabled() { ImGui::EndDisabled(); }
void set_next_width(float w) { ImGui::SetNextItemWidth(w < 0 ? -FLT_MIN : w * G.scale); }
void indent(float w) { ImGui::Indent(w * G.scale); }
void unindent(float w) { ImGui::Unindent(w * G.scale); }

bool begin_table(const std::string& id, int cols) {
  return ImGui::BeginTable(id.c_str(), cols, ImGuiTableFlags_SizingStretchProp | ImGuiTableFlags_NoSavedSettings);
}
void end_table() { ImGui::EndTable(); }
void table_setup_column(const std::string& label, float weight) {
  ImGui::TableSetupColumn(label.c_str(), weight > 0 ? ImGuiTableColumnFlags_WidthStretch : ImGuiTableColumnFlags_WidthFixed,
                          weight > 0 ? weight : 0.0f);
}
void table_next_row() { ImGui::TableNextRow(); }
void table_next_column() { ImGui::TableNextColumn(); }

bool begin_overlay(const std::string& id, float anchor_x, float anchor_y, float margin) {
  ImGuiViewport* vp = ImGui::GetMainViewport();
  ImVec2 pos(vp->WorkPos.x + vp->WorkSize.x * anchor_x, vp->WorkPos.y + vp->WorkSize.y * anchor_y);
  ImGui::SetNextWindowPos(ImVec2(pos.x, pos.y - margin * G.scale), ImGuiCond_Always, ImVec2(anchor_x, anchor_y));
  ImGui::PushStyleColor(ImGuiCol_WindowBg, ImGui::GetStyleColorVec4(ImGuiCol_PopupBg));
  ImGui::PushStyleColor(ImGuiCol_Border, ImGui::GetStyleColorVec4(ImGuiCol_Border));
  ImGui::PushStyleVar(ImGuiStyleVar_WindowBorderSize, 1.0f);
  ImGui::PushStyleVar(ImGuiStyleVar_WindowRounding, ImGui::GetStyle().FrameRounding);
  ImGui::PushStyleVar(ImGuiStyleVar_WindowPadding, ImVec2(14 * G.scale, 10 * G.scale));
  return ImGui::Begin(id.c_str(), nullptr,
                      ImGuiWindowFlags_NoDecoration | ImGuiWindowFlags_AlwaysAutoResize | ImGuiWindowFlags_NoInputs |
                          ImGuiWindowFlags_NoSavedSettings | ImGuiWindowFlags_NoFocusOnAppearing | ImGuiWindowFlags_NoNav);
}
void end_overlay() {
  ImGui::End();
  ImGui::PopStyleVar(3);
  ImGui::PopStyleColor(2);
}

bool text_input_active() { return ImGui::GetIO().WantTextInput; }
unsigned long long frame_count() { return G.frames; }
float ui_scale() { return G.scale; }
std::string info() { return G.renderer_name + " / " + G.video_driver; }

// ---------------------------------------------------------------- test hooks
void test_mouse_pos(float x, float y) { ImGui::GetIO().AddMousePosEvent(x, y); }
void test_mouse_button(int b, bool down) { ImGui::GetIO().AddMouseButtonEvent(b, down); }
void test_text(const std::string& s) { ImGui::GetIO().AddInputCharactersUTF8(s.c_str()); }
void test_key(const std::string& name, bool down) {
  static const std::pair<const char*, ImGuiKey> keys[] = {
      {"backspace", ImGuiKey_Backspace}, {"enter", ImGuiKey_Enter}, {"tab", ImGuiKey_Tab},
      {"left", ImGuiKey_LeftArrow}, {"right", ImGuiKey_RightArrow}, {"delete", ImGuiKey_Delete},
      {"home", ImGuiKey_Home}, {"end", ImGuiKey_End}, {"space", ImGuiKey_Space}};
  for (auto& k : keys)
    if (name == k.first) { ImGui::GetIO().AddKeyEvent(k.second, down); return; }
  throw std::runtime_error("unknown test key: " + name);
}
nb::bytes last_capture() { return nb::bytes((const char*)G.cap.data(), G.cap.size()); }

// ---- 0.3.0 widgets: coloured text, multiline, dropdown, scroll region, rows, matrix, clipboard
void text_colored(const std::string& s, float r, float g, float b, bool wrap) {
  ImGui::PushStyleColor(ImGuiCol_Text, ImVec4(r, g, b, 1.0f));
  if (wrap) ImGui::PushTextWrapPos(0.0f);
  ImGui::TextUnformatted(s.c_str());
  if (wrap) ImGui::PopTextWrapPos();
  ImGui::PopStyleColor();
  note_item();
}
void push_text_color(float r, float g, float b) { ImGui::PushStyleColor(ImGuiCol_Text, ImVec4(r, g, b, 1.0f)); }
void pop_text_color() { ImGui::PopStyleColor(); }
std::tuple<bool, std::string> input_multiline(const std::string& id, const std::string& value, float w,
                                              float h, bool readonly, bool wrap) {
  std::string v = value;
  ImGuiInputTextFlags f = ImGuiInputTextFlags_AllowTabInput;
  if (readonly) f |= ImGuiInputTextFlags_ReadOnly;
  if (!wrap) f |= ImGuiInputTextFlags_NoHorizontalScroll;  // (imgui wraps only via child; keep simple)
  bool ch = ImGui::InputTextMultiline(id.c_str(), &v, ImVec2(w < 0 ? -FLT_MIN : w * G.scale, h * G.scale), f);
  note_item();
  return {ch, v};
}
std::tuple<bool, int> combo(const std::string& id, const std::vector<std::string>& items, int idx, float width) {
  bool ch = false;
  ImGui::SetNextItemWidth(width < 0 ? -FLT_MIN : width * G.scale);
  const char* cur = (idx >= 0 && idx < (int)items.size()) ? items[idx].c_str() : "";
  if (ImGui::BeginCombo(id.c_str(), cur)) {
    for (int i = 0; i < (int)items.size(); i++) {
      bool sel = (i == idx);
      ImGui::PushID(i);
      if (ImGui::Selectable(items[i].c_str(), sel)) { idx = i; ch = true; }
      if (sel) ImGui::SetItemDefaultFocus();
      ImGui::PopID();
    }
    ImGui::EndCombo();
  }
  note_item();
  return {ch, idx};
}
bool begin_child(const std::string& id, float w, float h, bool border) {
  return ImGui::BeginChild(id.c_str(), ImVec2(w < 0 ? 0 : w * G.scale, h < 0 ? 0 : h * G.scale),
                           border ? ImGuiChildFlags_Borders : ImGuiChildFlags_None);
}
void end_child() { ImGui::EndChild(); note_item(); }
bool selectable(const std::string& label, bool selected, bool span) {
  bool r = ImGui::Selectable(label.c_str(), selected, span ? ImGuiSelectableFlags_SpanAllColumns : 0);
  note_item();
  return r;
}
// A square 0/1 matrix (e.g. a QR code) drawn as filled squares. `bits` holds n*n bytes, 1 = dark.
void draw_matrix(const nb::bytes& bits, int n, float px, float dr, float dg, float db, float lr, float lg, float lb) {
  if (n <= 0) return;
  float side = n * px * G.scale;
  ImVec2 p = ImGui::GetCursorScreenPos();
  ImGui::Dummy(ImVec2(side, side));
  note_item();
  ImDrawList* dl = ImGui::GetWindowDrawList();
  const unsigned char* d = (const unsigned char*)bits.c_str();
  size_t len = bits.size();
  float s = px * G.scale;
  dl->AddRectFilled(p, ImVec2(p.x + side, p.y + side), ImColor(lr, lg, lb, 1.0f));
  ImU32 dark = ImColor(dr, dg, db, 1.0f);
  for (int y = 0; y < n; y++)
    for (int x = 0; x < n; x++)
      if ((size_t)(y * n + x) < len && d[y * n + x])
        dl->AddRectFilled(ImVec2(p.x + x * s, p.y + y * s), ImVec2(p.x + (x + 1) * s, p.y + (y + 1) * s), dark);
}
void set_clipboard(const std::string& s) { SDL_SetClipboardText(s.c_str()); }
std::string get_clipboard() {
  char* t = SDL_GetClipboardText();
  std::string r = t ? t : "";
  if (t) SDL_free(t);
  return r;
}


// Is the named key pressed this frame? Names follow Tk keysyms: space, Return, Escape, Tab, Up..., a-z, 0-9, F1-F12.
bool key_pressed(const std::string& name) {
  static const std::map<std::string, ImGuiKey> k = {
      {"space", ImGuiKey_Space}, {"Return", ImGuiKey_Enter}, {"Escape", ImGuiKey_Escape}, {"Tab", ImGuiKey_Tab},
      {"BackSpace", ImGuiKey_Backspace}, {"Delete", ImGuiKey_Delete}, {"Up", ImGuiKey_UpArrow},
      {"Down", ImGuiKey_DownArrow}, {"Left", ImGuiKey_LeftArrow}, {"Right", ImGuiKey_RightArrow},
      {"Home", ImGuiKey_Home}, {"End", ImGuiKey_End}, {"Prior", ImGuiKey_PageUp}, {"Next", ImGuiKey_PageDown}};
  auto it = k.find(name);
  ImGuiKey key = ImGuiKey_None;
  if (it != k.end()) key = it->second;
  else if (name.size() == 1 && name[0] >= 'a' && name[0] <= 'z') key = (ImGuiKey)(ImGuiKey_A + (name[0] - 'a'));
  else if (name.size() == 1 && name[0] >= '0' && name[0] <= '9') key = (ImGuiKey)(ImGuiKey_0 + (name[0] - '0'));
  else if (name.size() >= 2 && name[0] == 'F') key = (ImGuiKey)(ImGuiKey_F1 + (atoi(name.c_str() + 1) - 1));
  if (key == ImGuiKey_None) return false;
  return ImGui::IsKeyPressed(key, false);
}


// ---- 0.4.0 widgets: menus, tabs, radio, spin, popups, tree, canvas
bool begin_main_menu_bar() { return ImGui::BeginMainMenuBar(); }
void end_main_menu_bar() { ImGui::EndMainMenuBar(); }
bool begin_menu(const std::string& label, bool enabled) { return ImGui::BeginMenu(label.c_str(), enabled); }
void end_menu() { ImGui::EndMenu(); }
// checked: -1 = no check mark, 0/1 = check item
bool menu_item(const std::string& label, const std::string& shortcut, int checked, bool enabled) {
  return ImGui::MenuItem(label.c_str(), shortcut.empty() ? nullptr : shortcut.c_str(), checked == 1, enabled);
}
void menu_separator() { ImGui::Separator(); }
bool begin_tab_bar(const std::string& id) { return ImGui::BeginTabBar(id.c_str()); }
void end_tab_bar() { ImGui::EndTabBar(); }
bool begin_tab_item(const std::string& label, bool select_now) {
  return ImGui::BeginTabItem(label.c_str(), nullptr, select_now ? ImGuiTabItemFlags_SetSelected : 0);
}
void end_tab_item() { ImGui::EndTabItem(); }
bool radio(const std::string& label, bool active) {
  bool r = ImGui::RadioButton(label.c_str(), active);
  note_item();
  return r;
}
std::tuple<bool, double> spin(const std::string& id, double v, double lo, double hi, double step, float w, int decimals) {
  char fmt[16];
  snprintf(fmt, sizeof fmt, "%%.%df", decimals < 0 ? 0 : decimals);
  ImGui::SetNextItemWidth(w < 0 ? -FLT_MIN : w * G.scale);
  double nv = v;
  bool ch = ImGui::InputDouble(id.c_str(), &nv, step, step * 5, fmt, ImGuiInputTextFlags_EnterReturnsTrue);
  if (nv < lo) nv = lo;
  if (nv > hi) nv = hi;
  note_item();
  return {ch && nv != v, nv};
}
void open_popup(const std::string& name) { ImGui::OpenPopup(name.c_str()); }
// 0.5.5: plain (non-modal) popups, for right-click menus (Menu.tk_popup)
bool begin_popup(const std::string& name) { return ImGui::BeginPopup(name.c_str()); }
void end_popup() { ImGui::EndPopup(); }
std::tuple<bool, bool> begin_modal(const std::string& name, float w, float h) {
  bool open = true;
  ImVec2 c = ImGui::GetMainViewport()->GetCenter();
  ImGui::SetNextWindowPos(c, ImGuiCond_Appearing, ImVec2(0.5f, 0.5f));
  if (w > 0) ImGui::SetNextWindowSize(ImVec2(w * G.scale, h > 0 ? h * G.scale : 0), ImGuiCond_Appearing);
  bool vis = ImGui::BeginPopupModal(name.c_str(), &open, ImGuiWindowFlags_NoSavedSettings);
  return {vis, open};
}
void end_modal() { ImGui::EndPopup(); }
void close_popup() { ImGui::CloseCurrentPopup(); }
// tree row: returns (open, clicked). leaf rows have no arrow and never push.
std::tuple<bool, bool> tree_node(const std::string& label, bool selected, bool leaf) {
  ImGuiTreeNodeFlags f = ImGuiTreeNodeFlags_SpanAllColumns | ImGuiTreeNodeFlags_OpenOnArrow |
                         ImGuiTreeNodeFlags_OpenOnDoubleClick;
  if (selected) f |= ImGuiTreeNodeFlags_Selected;
  if (leaf) f |= ImGuiTreeNodeFlags_Leaf | ImGuiTreeNodeFlags_NoTreePushOnOpen;
  bool open = ImGui::TreeNodeEx(label.c_str(), f);
  bool clicked = ImGui::IsItemClicked() && !ImGui::IsItemToggledOpen();
  note_item();
  return {open, clicked};
}
void tree_pop() { ImGui::TreePop(); }
void table_headers_row() { ImGui::TableHeadersRow(); }
// Canvas: an interactive rectangle with a drawing origin. Returns (x, y, hovered, down, pressed, released) in canvas pixels.
static ImVec2 g_cv_origin;
std::tuple<float, float, bool, bool, bool, bool> canvas_begin(const std::string& id, float w, float h, float r, float g,
                                                              float b) {
  ImVec2 sz(w * G.scale, h * G.scale);
  g_cv_origin = ImGui::GetCursorScreenPos();
  ImGui::InvisibleButton(id.c_str(), sz, ImGuiButtonFlags_MouseButtonLeft);
  note_item();
  ImDrawList* dl = ImGui::GetWindowDrawList();
  dl->PushClipRect(g_cv_origin, ImVec2(g_cv_origin.x + sz.x, g_cv_origin.y + sz.y), true);
  dl->AddRectFilled(g_cv_origin, ImVec2(g_cv_origin.x + sz.x, g_cv_origin.y + sz.y), ImColor(r, g, b, 1.0f));
  ImVec2 m = ImGui::GetMousePos();
  return {(m.x - g_cv_origin.x) / G.scale, (m.y - g_cv_origin.y) / G.scale, ImGui::IsItemHovered(),
          ImGui::IsItemActive(), ImGui::IsItemClicked(ImGuiMouseButton_Left),
          ImGui::IsMouseReleased(ImGuiMouseButton_Left) && ImGui::IsItemHovered()};
}
void canvas_end() { ImGui::GetWindowDrawList()->PopClipRect(); }
static ImVec2 cv_pt(float x, float y) { return ImVec2(g_cv_origin.x + x * G.scale, g_cv_origin.y + y * G.scale); }
static ImU32 cv_col(float r, float g, float b, float a) { return ImColor(r, g, b, a); }
void cv_line(float x1, float y1, float x2, float y2, float r, float g, float b, float width) {
  ImGui::GetWindowDrawList()->AddLine(cv_pt(x1, y1), cv_pt(x2, y2), cv_col(r, g, b, 1.f), width * G.scale);
}
// fill alpha < 0 = no fill; outline alpha < 0 = no outline
void cv_rect(float x1, float y1, float x2, float y2, float fr, float fg, float fb, float fa, float orr, float og,
             float ob, float oa, float width) {
  ImDrawList* dl = ImGui::GetWindowDrawList();
  if (fa >= 0) dl->AddRectFilled(cv_pt(x1, y1), cv_pt(x2, y2), cv_col(fr, fg, fb, fa));
  if (oa >= 0) dl->AddRect(cv_pt(x1, y1), cv_pt(x2, y2), cv_col(orr, og, ob, oa), 0, 0, width * G.scale);
}
void cv_oval(float x1, float y1, float x2, float y2, float fr, float fg, float fb, float fa, float orr, float og,
             float ob, float oa, float width) {
  ImDrawList* dl = ImGui::GetWindowDrawList();
  ImVec2 a = cv_pt(x1, y1), b = cv_pt(x2, y2);
  // ImGui only has circles; an ellipse is a scaled polyline
  const int N = 48;
  std::vector<ImVec2> pts;
  float cx = (a.x + b.x) / 2, cy = (a.y + b.y) / 2, rx = (b.x - a.x) / 2, ry = (b.y - a.y) / 2;
  for (int i = 0; i < N; i++) pts.push_back(ImVec2(cx + rx * cosf(6.2831853f * i / N), cy + ry * sinf(6.2831853f * i / N)));
  if (fa >= 0) dl->AddConvexPolyFilled(pts.data(), N, cv_col(fr, fg, fb, fa));
  if (oa >= 0) dl->AddPolyline(pts.data(), N, cv_col(orr, og, ob, oa), ImDrawFlags_Closed, width * G.scale);
}
void cv_poly(const std::vector<float>& xy, float fr, float fg, float fb, float fa, float orr, float og, float ob,
             float oa, float width) {
  ImDrawList* dl = ImGui::GetWindowDrawList();
  std::vector<ImVec2> pts;
  for (size_t i = 0; i + 1 < xy.size(); i += 2) pts.push_back(cv_pt(xy[i], xy[i + 1]));
  if (pts.size() < 3) return;
  if (fa >= 0) dl->AddConcavePolyFilled(pts.data(), (int)pts.size(), cv_col(fr, fg, fb, fa));
  if (oa >= 0) dl->AddPolyline(pts.data(), (int)pts.size(), cv_col(orr, og, ob, oa), ImDrawFlags_Closed, width * G.scale);
}
void cv_text(float x, float y, const std::string& s, float r, float g, float b) {
  ImGui::GetWindowDrawList()->AddText(cv_pt(x, y), cv_col(r, g, b, 1.f), s.c_str());
}


// ---- 0.5.0: images, rich text, editable combo, row colours, mouse state
// Textures live in the SDL renderer. Handle = index into g_tex (0 = none).
int texture_create(nb::bytes rgba, int w, int h) {
  if (!G.ren || w <= 0 || h <= 0 || (size_t)rgba.size() < (size_t)w * h * 4) return 0;
  SDL_Texture* t = SDL_CreateTexture(G.ren, SDL_PIXELFORMAT_ABGR8888, SDL_TEXTUREACCESS_STATIC, w, h);
  if (!t) return 0;
  SDL_UpdateTexture(t, nullptr, rgba.c_str(), w * 4);
  SDL_SetTextureBlendMode(t, SDL_BLENDMODE_BLEND);
  for (size_t i = 1; i < g_tex.size(); i++)
    if (!g_tex[i]) { g_tex[i] = t; return (int)i; }
  g_tex.push_back(t);
  return (int)g_tex.size() - 1;
}
void texture_free(int hnd) {
  if (hnd > 0 && hnd < (int)g_tex.size() && g_tex[hnd]) { SDL_DestroyTexture(g_tex[hnd]); g_tex[hnd] = nullptr; }
}
static ImTextureRef tex_ref(int hnd) { return ImTextureRef((ImTextureID)(intptr_t)g_tex[hnd]); }
bool image(int hnd, float w, float h) {
  if (hnd <= 0 || hnd >= (int)g_tex.size() || !g_tex[hnd]) return false;
  ImGui::Image(tex_ref(hnd), ImVec2(w * G.scale, h * G.scale));
  note_item();
  return ImGui::IsItemClicked();
}
void cv_image(int hnd, float x, float y, float w, float h) {
  if (hnd <= 0 || hnd >= (int)g_tex.size() || !g_tex[hnd]) return;
  ImGui::GetWindowDrawList()->AddImage(tex_ref(hnd), cv_pt(x, y), cv_pt(x + w, y + h));
}
// Rich text: runs of (text, fg rgb, bg rgba(a<0 = none), underline). Word-wraps inside width w (<=0 = available).
void rich_text(const std::vector<std::tuple<std::string, float, float, float, float, float, float, float, bool>>& runs,
               float w) {
  ImDrawList* dl = ImGui::GetWindowDrawList();
  ImVec2 o = ImGui::GetCursorScreenPos();
  float W = w > 0 ? w * G.scale : ImGui::GetContentRegionAvail().x;
  float lh = ImGui::GetTextLineHeight(), x = 0, y = 0;
  for (auto& r : runs) {
    const std::string& s = std::get<0>(r);
    ImU32 fg = std::get<1>(r) < 0 ? ImGui::GetColorU32(ImGuiCol_Text)  // < 0 = theme text colour
                                  : (ImU32)ImColor(std::get<1>(r), std::get<2>(r), std::get<3>(r), 1.f);
    bool bg = std::get<7>(r) >= 0;
    ImU32 bc = ImColor(std::get<4>(r), std::get<5>(r), std::get<6>(r), bg ? std::get<7>(r) : 0.f);
    size_t i = 0;
    while (i < s.size()) {
      if (s[i] == '\n') { x = 0; y += lh; i++; continue; }
      size_t j = i;  // one word plus its trailing spaces
      while (j < s.size() && s[j] != '\n' && s[j] != ' ') j++;
      while (j < s.size() && s[j] == ' ') j++;
      ImVec2 sz = ImGui::CalcTextSize(s.c_str() + i, s.c_str() + j);
      if (x > 0 && x + sz.x > W) { x = 0; y += lh; }
      ImVec2 p(o.x + x, o.y + y);
      if (bg) dl->AddRectFilled(p, ImVec2(p.x + sz.x, p.y + lh), bc);
      dl->AddText(p, fg, s.c_str() + i, s.c_str() + j);
      if (std::get<8>(r)) dl->AddLine(ImVec2(p.x, p.y + lh - 1), ImVec2(p.x + sz.x, p.y + lh - 1), fg);
      x += sz.x;
      i = j;
    }
  }
  ImGui::Dummy(ImVec2(W, y + lh));
  note_item();
}
// Editable combo (ttk.Combobox default): returns (changed, text, picked index or -1)
std::tuple<bool, std::string, int> combo_edit(const std::string& id, const std::string& value,
                                              const std::vector<std::string>& items, float w, bool reload) {
  ImGui::PushID(id.c_str());
  ImGui::BeginGroup();
  float bw = ImGui::GetFrameHeight();
  float full = w > 0 ? w * G.scale : ImGui::CalcItemWidth();
  char buf[1024];
  snprintf(buf, sizeof buf, "%s", value.c_str());
  ImGui::SetNextItemWidth(std::max(40.f, full - bw));
  if (reload)  // the value was set from code while the user had the box focused
    if (ImGuiInputTextState* st = ImGui::GetInputTextState(ImGui::GetID("##t"))) st->ReloadUserBufAndMoveToEnd();
  bool ch = ImGui::InputText("##t", buf, sizeof buf);
  ImVec2 mn = ImGui::GetItemRectMin();
  ImGui::SameLine(0, 0);
  if (ImGui::ArrowButton("##a", ImGuiDir_Down)) ImGui::OpenPopup("##p");
  int picked = -1;
  ImGui::SetNextWindowPos(ImVec2(mn.x, ImGui::GetItemRectMax().y));
  ImGui::SetNextWindowSizeConstraints(ImVec2(full, 0), ImVec2(full, 300 * G.scale));
  if (ImGui::BeginPopup("##p")) {
    for (int i = 0; i < (int)items.size(); i++)
      if (ImGui::Selectable(items[i].c_str(), items[i] == value)) picked = i;
    ImGui::EndPopup();
  }
  ImGui::EndGroup();
  ImGui::PopID();
  note_item();
  std::string out = picked >= 0 ? items[picked] : std::string(buf);
  return {ch || picked >= 0, out, picked};
}
// background behind the next line-high item (Listbox itemconfig(bg=))
void fill_line(float r, float g, float b, float a) {
  ImVec2 p = ImGui::GetCursorScreenPos();
  ImGui::GetWindowDrawList()->AddRectFilled(
      p, ImVec2(p.x + ImGui::GetContentRegionAvail().x, p.y + ImGui::GetTextLineHeightWithSpacing()), ImColor(r, g, b, a));
}
// wm_attributes: topmost / alpha / fullscreen
bool window_attr(const std::string& k, double v) {
  if (!G.win) return false;
  if (k == "topmost") return SDL_SetWindowAlwaysOnTop(G.win, v != 0);
  if (k == "alpha") return SDL_SetWindowOpacity(G.win, (float)v);
  if (k == "fullscreen") return SDL_SetWindowFullscreen(G.win, v != 0);
  return false;
}
void set_next_open(bool o) { ImGui::SetNextItemOpen(o, ImGuiCond_Always); }
void table_row_bg(float r, float g, float b, float a) {
  ImGui::TableSetBgColor(ImGuiTableBgTarget_RowBg0, ImColor(r, g, b, a));
}
// mouse in UI pixels: (x, y, down, pressed, released, double, ctrl, shift)
std::tuple<float, float, bool, bool, bool, bool, bool, bool> mouse_state() {
  ImGuiIO& io = ImGui::GetIO();
  return {io.MousePos.x / G.scale, io.MousePos.y / G.scale, io.MouseDown[0], ImGui::IsMouseClicked(0),
          ImGui::IsMouseReleased(0), ImGui::IsMouseDoubleClicked(0), io.KeyCtrl, io.KeyShift};
}
// 0.5.5: the rest of the mouse for generic bindings:
// (right clicked, middle clicked, wheel steps, left released, right released, middle released, left down, mouse moved)
std::tuple<bool, bool, float, bool, bool, bool, bool, bool> mouse_extra() {
  ImGuiIO& io = ImGui::GetIO();
  bool moved = io.MouseDelta.x != 0.0f || io.MouseDelta.y != 0.0f;
  return {ImGui::IsMouseClicked(1), ImGui::IsMouseClicked(2), io.MouseWheel, ImGui::IsMouseReleased(0),
          ImGui::IsMouseReleased(1), ImGui::IsMouseReleased(2), io.MouseDown[0], moved};
}
// keyboard focus of the last item (<FocusIn>/<FocusOut>): the item is being edited or pressed. (ImGui's keyboard-
// navigation focus stays on an entry after a click elsewhere, so it is not used: tkinter's focus moves on click.)
bool item_focused() { return ImGui::IsItemActive(); }
// last item rect in UI pixels (item_rect is in screen pixels)
std::tuple<float, float, float, float> item_rect_ui() {
  return {G.last_min.x / G.scale, G.last_min.y / G.scale, G.last_size.x / G.scale, G.last_size.y / G.scale};
}

std::tuple<int, int> capture_size() { return {G.cap_w, G.cap_h}; }

}  // namespace

NB_MODULE(_core, m) {
  m.doc() = "TK 4K native core (SDL3 + Dear ImGui)";
  m.def("init", &init, nb::arg("title"), nb::arg("w"), nb::arg("h"), nb::arg("resizable") = true);
  m.def("shutdown", &shutdown);
  m.def("pump", &pump, nb::arg("draw"), nb::arg("timeout_ms") = -1);
  m.def("step", &step, nb::arg("draw"), nb::arg("n") = 2, nb::arg("capture") = false);
  m.def("wake", &wake, nb::arg("frames") = 2);
  m.def("request_quit", &request_quit);
  m.def("window_size", &window_size);
  m.def("set_title", &set_title);
  m.def("set_min_size", &set_min_size);
  m.def("set_theme", &set_theme);
  m.def("set_font_memory", &set_font_memory);
  m.def("item_rect", &item_rect);
  m.def("item_hovered", &item_hovered);
  m.def("item_active", &item_active);
  m.def("item_enter", &item_enter);
  m.def("system_dark", &system_dark);
  m.def("begin_root", &begin_root);
  m.def("end_root", &end_root);
  m.def("text", &text, nb::arg("s"), nb::arg("dim") = false, nb::arg("align") = false);
  m.def("text_wrapped", &text_wrapped, nb::arg("s"), nb::arg("dim") = false);
  m.def("button", &button, nb::arg("label"), nb::arg("w") = 0.f, nb::arg("h") = 0.f, nb::arg("primary") = false);
  m.def("input_text", &input_text);
  m.def("checkbox", &checkbox);
  m.def("slider", &slider);
  m.def("progress", &progress);
  m.def("separator", &separator);
  m.def("spacing", &spacing);
  m.def("same_line", &same_line, nb::arg("offset") = 0.f, nb::arg("spacing") = -1.f);
  m.def("begin_group", &begin_group);
  m.def("end_group", &end_group);
  m.def("push_id", &push_id);
  m.def("pop_id", &pop_id);
  m.def("push_spacing", &push_spacing);
  m.def("pop_spacing", &pop_spacing);
  m.def("begin_disabled", &begin_disabled);
  m.def("end_disabled", &end_disabled);
  m.def("set_next_width", &set_next_width);
  m.def("indent", &indent);
  m.def("unindent", &unindent);
  m.def("begin_table", &begin_table);
  m.def("end_table", &end_table);
  m.def("table_setup_column", &table_setup_column);
  m.def("table_next_row", &table_next_row);
  m.def("table_next_column", &table_next_column);
  m.def("begin_overlay", &begin_overlay);
  m.def("end_overlay", &end_overlay);
  m.def("text_input_active", &text_input_active);
  m.def("frame_count", &frame_count);
  m.def("ui_scale", &ui_scale);
  m.def("info", &info);
  m.def("text_colored", &text_colored, nb::arg("s"), nb::arg("r"), nb::arg("g"), nb::arg("b"), nb::arg("wrap") = false);
  m.def("push_text_color", &push_text_color);
  m.def("pop_text_color", &pop_text_color);
  m.def("input_multiline", &input_multiline, nb::arg("id"), nb::arg("value"), nb::arg("w") = -1.f, nb::arg("h") = 120.f,
        nb::arg("readonly") = false, nb::arg("wrap") = true);
  m.def("combo", &combo);
  m.def("begin_child", &begin_child, nb::arg("id"), nb::arg("w") = -1.f, nb::arg("h") = 150.f, nb::arg("border") = true);
  m.def("end_child", &end_child);
  m.def("selectable", &selectable, nb::arg("label"), nb::arg("selected") = false, nb::arg("span") = false);
  m.def("draw_matrix", &draw_matrix);
  m.def("set_clipboard", &set_clipboard);
  m.def("get_clipboard", &get_clipboard);
  m.def("key_pressed", &key_pressed);
  m.def("begin_main_menu_bar", &begin_main_menu_bar);
  m.def("end_main_menu_bar", &end_main_menu_bar);
  m.def("begin_menu", &begin_menu);
  m.def("end_menu", &end_menu);
  m.def("menu_item", &menu_item);
  m.def("menu_separator", &menu_separator);
  m.def("begin_tab_bar", &begin_tab_bar);
  m.def("end_tab_bar", &end_tab_bar);
  m.def("begin_tab_item", &begin_tab_item);
  m.def("end_tab_item", &end_tab_item);
  m.def("radio", &radio);
  m.def("spin", &spin);
  m.def("open_popup", &open_popup);
  m.def("begin_popup", &begin_popup);
  m.def("end_popup", &end_popup);
  m.def("begin_modal", &begin_modal);
  m.def("end_modal", &end_modal);
  m.def("close_popup", &close_popup);
  m.def("tree_node", &tree_node);
  m.def("tree_pop", &tree_pop);
  m.def("table_headers_row", &table_headers_row);
  m.def("canvas_begin", &canvas_begin);
  m.def("canvas_end", &canvas_end);
  m.def("cv_line", &cv_line);
  m.def("cv_rect", &cv_rect);
  m.def("cv_oval", &cv_oval);
  m.def("cv_poly", &cv_poly);
  m.def("cv_text", &cv_text);

  m.def("texture_create", &texture_create);
  m.def("texture_free", &texture_free);
  m.def("image", &image);
  m.def("cv_image", &cv_image);
  m.def("rich_text", &rich_text, nb::arg("runs"), nb::arg("w") = -1.f);
  m.def("combo_edit", &combo_edit, nb::arg("id"), nb::arg("value"), nb::arg("items"), nb::arg("w") = -1.f,
        nb::arg("reload") = false);
  m.def("table_row_bg", &table_row_bg);
  m.def("set_next_open", &set_next_open);
  m.def("fill_line", &fill_line);
  m.def("window_attr", &window_attr);
  m.def("mouse_state", &mouse_state);
  m.def("mouse_extra", &mouse_extra);
  m.def("item_focused", &item_focused);
  m.def("item_rect_ui", &item_rect_ui);
  m.def("test_mouse_pos", &test_mouse_pos);
  m.def("test_mouse_button", &test_mouse_button);
  m.def("test_text", &test_text);
  m.def("test_key", &test_key);
  m.def("last_capture", &last_capture);
  m.def("capture_size", &capture_size);
}
