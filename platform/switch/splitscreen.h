/* Single-Switch 2-Player Local Co-op / Vertical Split-Screen Versus for Super3DX+.
 * Lives entirely in platform/switch/ so zero upstream src/ files need modification.
 *
 * Features:
 * - Vertical Left/Right Split-Screen (640x720 Left for Player 1, 640x720 Right for Player 2).
 * - Native libnx controller support for both Full Controllers (Pro Controller, Dual Joy-Con,
 *   Handheld) AND Half Joy-Cons (Single Left or Single Right Joy-Con held horizontally with
 *   90-degree stick/button rotation and SL/SR shifting).
 * - Official Nintendo Switch Joy-Con / Controller Pairing Applet (hidLaShowControllerSupport).
 * - Player 2 Car Select in the Versus Lobby supporting both Saved Garage Cars (from garage1..4
 *   with full tune, aero, wheels, color, and card name) and New Car Select (any Maker, Model,
 *   Color, Tune/HP, and AT/MT transmission).
 * - Dual recompiled arcade physics contexts (p1_ctx and p2_ctx) linked over localhost UDP.
 */
#ifndef SWITCH_SPLITSCREEN_H
#define SWITCH_SPLITSCREEN_H

/* Initialize dual controller support (Full + Single Horizontal Joy-Cons), P2 rumble, and save/data paths. */
void splitscreen_init(const char *data_dir, const char *save_dir);

/* Clean up sockets, stop P2 rumble, and free P2 physics memory on exit. */
void splitscreen_quit(void);

/* Launch the official Nintendo Switch Controller Support Applet (Joy-Con pairing screen). */
void splitscreen_show_controller_applet(void);

/* Poll libnx Npad controllers for Player 1 (when using a Single Horizontal Joy-Con) and Player 2.
 * Returns 1 if Player 1 is currently using a Single Horizontal Joy-Con (so SDL2 events for P1
 * should be ignored in favor of rotated Npad inputs), or 0 if Player 1 is using a Full Controller. */
int splitscreen_poll_pads(void (*p1_btn_cb)(int code, int down), void (*p1_axis_cb)(int axis, int val));

/* Returns 1 while a 2-player local split-screen race is active on screen. */
int splitscreen_is_active(void);

/* Toggle Player 1's camera view (Behind / Roof) during split-screen without hiding P1's car in P2's view. */
void splitscreen_p1_toggle_camera(void);

/* Run one display frame:
 * - In menus: runs app_frame(dt) and draws the Local Co-op Join & P2 Car Select UI on MENU_VS.
 * - In a 2-player split-screen race: runs Pass 1 (Left 640x720, P1) and Pass 2 (Right 640x720, P2). */
void splitscreen_frame(float dt, int win_w, int win_h, int fb_w, int fb_h, unsigned int target_fbo);

#endif
