import tkinter as tk
from tkinter import ttk, messagebox
import time
import math
import sys
import os

try:
    import winsound
except ImportError:
    winsound = None

class HanoiGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Torres de Hanói - Versión Portable")
        self.root.geometry("980x660")
        self.root.minsize(860, 580)
        self.root.configure(bg="#181825")

        # Configuración del juego
        self.num_disks = 4
        self.min_disks = 3
        self.max_disks = 8
        self.moves_count = 0
        self.selected_peg = None
        self.is_solving = False
        self.cancel_solving = False
        self.active_code_line = None  # Línea resaltada del algoritmo

        # Torres fijas: A (inicio), B (auxiliar), C (destino)
        self.pegs = {'A': [], 'B': [], 'C': []}

        # Paleta de colores vibrante para los discos
        self.disk_colors = [
            ("#f38ba8", "#eba0ac"),  # Coral suave
            ("#fab387", "#f5c2e7"),  # Durazno pastel
            ("#f9e2af", "#fbf1c7"),  # Dorado / Amarillo
            ("#a6e3a1", "#94e2d5"),  # Menta / Esmeralda
            ("#89dceb", "#74c7ec"),  # Cian cielo
            ("#89b4fa", "#b4befe"),  # Azul zafiro
            ("#cba6f7", "#b4befe"),  # Púrpura lavanda
            ("#eba0ac", "#fab387"),  # Rosa fresa
        ]

        self.setup_ui()
        self.reset_game()

    def setup_ui(self):
        # --- Barra superior de controles ---
        control_frame = tk.Frame(self.root, bg="#1e1e2e", pady=10, padx=16, relief=tk.FLAT)
        control_frame.pack(fill=tk.X, side=tk.TOP)

        # Control de Discos
        lbl_disks_title = tk.Label(control_frame, text="Discos:", font=("Segoe UI", 11, "bold"), fg="#cdd6f4", bg="#1e1e2e")
        lbl_disks_title.pack(side=tk.LEFT, padx=(5, 8))

        self.btn_sub = tk.Button(control_frame, text="➖", font=("Segoe UI", 10, "bold"), bg="#313244", fg="#ffffff",
                                 activebackground="#45475a", activeforeground="#ffffff", relief=tk.FLAT,
                                 command=self.decrease_disks, width=3, cursor="hand2")
        self.btn_sub.pack(side=tk.LEFT, padx=2)

        self.lbl_num_disks = tk.Label(control_frame, text=str(self.num_disks), font=("Segoe UI", 13, "bold"),
                                      fg="#f9e2af", bg="#1e1e2e", width=3)
        self.lbl_num_disks.pack(side=tk.LEFT, padx=3)

        self.btn_add = tk.Button(control_frame, text="➕", font=("Segoe UI", 10, "bold"), bg="#313244", fg="#ffffff",
                                 activebackground="#45475a", activeforeground="#ffffff", relief=tk.FLAT,
                                 command=self.increase_disks, width=3, cursor="hand2")
        self.btn_add.pack(side=tk.LEFT, padx=(2, 22))

        # Botón Reiniciar
        self.btn_reset = tk.Button(control_frame, text="🔄 Reiniciar", font=("Segoe UI", 10, "bold"),
                                   bg="#313244", fg="#cdd6f4", activebackground="#45475a", activeforeground="#ffffff",
                                   relief=tk.FLAT, padx=14, pady=5, cursor="hand2", command=self.reset_game)
        self.btn_reset.pack(side=tk.LEFT, padx=6)

        # Botón Resolver Solo
        self.btn_solve = tk.Button(control_frame, text="⚡ Resolver Solo", font=("Segoe UI", 10, "bold"),
                                   bg="#a6e3a1", fg="#11111b", activebackground="#94e2d5", activeforeground="#11111b",
                                   relief=tk.FLAT, padx=16, pady=5, cursor="hand2", command=self.toggle_auto_solve)
        self.btn_solve.pack(side=tk.LEFT, padx=8)

        # Selector de Velocidad
        lbl_speed = tk.Label(control_frame, text="Velocidad:", font=("Segoe UI", 10), fg="#a6adc8", bg="#1e1e2e")
        lbl_speed.pack(side=tk.LEFT, padx=(18, 6))

        self.speed_var = tk.StringVar(value="Normal")
        speed_menu = ttk.Combobox(control_frame, textvariable=self.speed_var, values=["Lento", "Normal", "Rápido"],
                                  state="readonly", width=8, font=("Segoe UI", 9))
        speed_menu.pack(side=tk.LEFT, padx=4)

        # Contador de movimientos actual
        self.lbl_moves_top = tk.Label(control_frame, text="", font=("Segoe UI", 11, "bold"), fg="#89b4fa", bg="#1e1e2e")
        self.lbl_moves_top.pack(side=tk.RIGHT, padx=10)

        # --- Canvas principal ---
        self.canvas = tk.Canvas(self.root, bg="#11111b", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=16, pady=(10, 8))
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        self.canvas.bind("<Configure>", lambda e: self.draw_scene())

        # --- Barra inferior estilizada (Mínimo de movimientos y ayuda) ---
        bottom_frame = tk.Frame(self.root, bg="#181825", pady=8, padx=20)
        bottom_frame.pack(fill=tk.X, side=tk.BOTTOM)

        # Panel inferior: Mínimo requerido destacado
        self.lbl_min_formula = tk.Label(
            bottom_frame,
            text="",
            font=("Segoe UI", 12, "bold"),
            fg="#fab387",
            bg="#181825"
        )
        self.lbl_min_formula.pack(side=tk.TOP, pady=(0, 3))

        self.lbl_status = tk.Label(
            bottom_frame,
            text="",
            font=("Segoe UI", 10),
            fg="#a6adc8",
            bg="#181825"
        )
        self.lbl_status.pack(side=tk.BOTTOM)

    def get_speed_delay(self):
        val = self.speed_var.get()
        if val == "Lento":
            return 0.45
        elif val == "Rápido":
            return 0.09
        return 0.22

    def increase_disks(self):
        if self.is_solving:
            return
        if self.num_disks < self.max_disks:
            self.num_disks += 1
            self.lbl_num_disks.config(text=str(self.num_disks))
            self.reset_game()

    def decrease_disks(self):
        if self.is_solving:
            return
        if self.num_disks > self.min_disks:
            self.num_disks -= 1
            self.lbl_num_disks.config(text=str(self.num_disks))
            self.reset_game()

    def reset_game(self):
        if self.is_solving:
            self.cancel_solving = True
            self.is_solving = False
            self.btn_solve.config(text="⚡ Resolver Solo", bg="#a6e3a1", fg="#11111b")

        self.pegs = {
            'A': list(range(self.num_disks, 0, -1)),
            'B': [],
            'C': []
        }
        self.selected_peg = None
        self.moves_count = 0
        self.active_code_line = None
        self.min_moves = (2 ** self.num_disks) - 1

        self.update_stats()
        self.lbl_status.config(
            text="Haz clic en una torre para levantar su disco superior y luego en la torre destino para moverlo.",
            fg="#cdd6f4"
        )
        self.draw_scene()

    def update_stats(self):
        self.lbl_moves_top.config(text=f"Movimientos realizados: {self.moves_count}")
        self.lbl_min_formula.config(
            text=f"🎯 Mínimo de movimientos necesarios para resolverlo: 2^{self.num_disks} - 1 = {self.min_moves} movimientos"
        )

    def get_peg_geometry(self):
        w = max(self.canvas.winfo_width(), 700)
        h = max(self.canvas.winfo_height(), 400)

        base_y = h - 65
        pole_height = h * 0.58
        pole_top = base_y - pole_height

        # Distribuir las 3 torres en el 72% izquierdo para dejar espacio al algoritmo a la derecha
        usable_w = w * 0.72
        spacing = usable_w / 4

        pegs_x = {
            'A': spacing * 1,
            'B': spacing * 2,
            'C': spacing * 3
        }
        return pegs_x, base_y, pole_top, pole_height, w, h

    def draw_code_box(self, w, h):
        """Dibuja en la esquina superior derecha la tarjeta del algoritmo de solución solicitado."""
        box_w = 265
        box_h = 195
        box_x2 = w - 18
        box_x1 = box_x2 - box_w
        box_y1 = 16
        box_y2 = box_y1 + box_h

        # Fondo del recuadro de código estilo editor moderno
        self.canvas.create_rectangle(box_x1, box_y1, box_x2, box_y2, fill="#1e1e2e", outline="#45475a", width=2)
        
        # Encabezado del recuadro
        self.canvas.create_rectangle(box_x1, box_y1, box_x2, box_y1 + 30, fill="#252538", outline="#45475a", width=1)
        self.canvas.create_text(box_x1 + 12, box_y1 + 15, text="⚡ Algoritmo de Solución:", anchor="w",
                                font=("Segoe UI", 9, "bold"), fill="#89dceb")

        # Líneas de código
        code_lines = [
            ("def hanoi(n, a, b, c):", [("def ", "#f38ba8"), ("hanoi", "#89b4fa"), ("(n, a, b, c):", "#cdd6f4")]),
            ("    if n == 0: return", [("    if ", "#f38ba8"), ("n == 0: ", "#cdd6f4"), ("return", "#f38ba8")]),
            ("    hanoi(n-1, a, c, b)", [("    hanoi", "#89b4fa"), ("(n-1, a, c, b)", "#f9e2af")]),
            ("    move(a, c)", [("    move", "#a6e3a1"), ("(a, c)", "#fab387")]),
            ("    hanoi(n-1, b, a, c)", [("    hanoi", "#89b4fa"), ("(n-1, b, a, c)", "#f9e2af")]),
        ]

        start_y = box_y1 + 42
        line_height = 24

        for idx, (plain_text, tokens) in enumerate(code_lines):
            ly = start_y + idx * line_height
            
            # Resaltar la línea activa durante la resolución automática
            is_active = (self.active_code_line == idx)
            if is_active:
                self.canvas.create_rectangle(box_x1 + 4, ly - 3, box_x2 - 4, ly + line_height - 5,
                                             fill="#313244", outline="#a6e3a1", width=1)
                self.canvas.create_text(box_x1 + 8, ly + 8, text="▶", fill="#a6e3a1", font=("Segoe UI", 8, "bold"))

            # Renderizar tokens
            curr_x = box_x1 + (22 if is_active else 14)
            for text_chunk, color in tokens:
                tid = self.canvas.create_text(curr_x, ly + 8, text=text_chunk, anchor="w",
                                              font=("Consolas", 9, "bold" if is_active else "normal"), fill=color)
                bbox = self.canvas.bbox(tid)
                if bbox:
                    curr_x = bbox[2]

        # Pie del recuadro
        self.canvas.create_text(box_x1 + 14, box_y2 - 14, text="Complejidad: O(2ⁿ) pasos",
                                anchor="w", font=("Segoe UI", 8, "italic"), fill="#6c7086")

    def draw_scene(self):
        self.canvas.delete("all")
        pegs_x, base_y, pole_top, pole_height, w, h = self.get_peg_geometry()

        # 1. Dibujar el recuadro del algoritmo arriba a la derecha
        self.draw_code_box(w, h)

        # 2. Dibujar base de las torres
        base_left = pegs_x['A'] - (w * 0.12)
        base_right = pegs_x['C'] + (w * 0.12)
        self.canvas.create_rectangle(base_left, base_y, base_right, base_y + 24,
                                     fill="#252538", outline="#45475a", width=2)

        # 3. Dibujar postes y etiquetas
        labels = {
            'A': ("Torre A", "INICIO", "#a6e3a1"),
            'B': ("Torre B", "AUXILIAR", "#89b4fa"),
            'C': ("Torre C", "DESTINO (META)", "#f9e2af")
        }

        pole_width = 12
        for peg_id, px in pegs_x.items():
            is_sel = (self.selected_peg == peg_id)
            pole_color = "#f9e2af" if is_sel else "#45475a"
            pole_outline = "#fab387" if is_sel else ""

            # Poste vertical
            self.canvas.create_rectangle(px - pole_width / 2, pole_top, px + pole_width / 2, base_y,
                                         fill=pole_color, outline=pole_outline, width=2 if is_sel else 0)

            # Etiqueta de la torre
            name, role, tag_col = labels[peg_id]
            self.canvas.create_text(px, base_y + 38, text=name, fill="#cdd6f4",
                                    font=("Segoe UI", 11, "bold"), justify=tk.CENTER)
            self.canvas.create_text(px, base_y + 54, text=role, fill=tag_col,
                                    font=("Segoe UI", 8, "bold"), justify=tk.CENTER)

        # 4. Dibujar discos
        disk_height = min(28, (pole_height - 35) / max(self.num_disks, 5))
        max_disk_w = (pegs_x['B'] - pegs_x['A']) * 0.88
        min_disk_w = 48

        for peg_id, disk_list in self.pegs.items():
            px = pegs_x[peg_id]
            for i, disk_size in enumerate(disk_list):
                dw = min_disk_w + (disk_size - 1) * ((max_disk_w - min_disk_w) / max(self.num_disks - 1, 1))

                is_lifted = (self.selected_peg == peg_id and i == len(disk_list) - 1)
                if is_lifted:
                    y_bottom = pole_top - 22
                else:
                    y_bottom = base_y - (i * (disk_height + 3))

                y_top = y_bottom - disk_height
                x1 = px - dw / 2
                x2 = px + dw / 2

                # Color del disco
                c_main, c_light = self.disk_colors[(disk_size - 1) % len(self.disk_colors)]
                border_color = "#ffffff" if is_lifted else "#11111b"
                border_width = 2 if is_lifted else 1

                # Rectángulo del disco
                self.canvas.create_rectangle(x1, y_top, x2, y_bottom, fill=c_main, outline=border_color,
                                             width=border_width)
                
                # Efecto sutil de relieve / brillo superior
                self.canvas.create_line(x1 + 3, y_top + 2, x2 - 3, y_top + 2, fill=c_light, width=2)

                # Número de tamaño en el centro
                self.canvas.create_text(px, (y_top + y_bottom) / 2, text=str(disk_size),
                                        fill="#11111b", font=("Segoe UI", int(disk_height * 0.48), "bold"))

        # 5. Mensaje de victoria cuando todos los discos estén en la Torre C
        if len(self.pegs['C']) == self.num_disks and not self.is_solving and self.moves_count > 0:
            card_w = 400
            card_h = 75
            cx = w * 0.38
            cy = 50
            self.canvas.create_rectangle(cx - card_w/2, cy - card_h/2, cx + card_w/2, cy + card_h/2,
                                         fill="#a6e3a1", outline="#11111b", width=2)
            self.canvas.create_text(cx, cy - 12, text="🎉 ¡FELICITACIONES! HAS GANADO 🎉", fill="#11111b",
                                    font=("Segoe UI", 12, "bold"))
            self.canvas.create_text(cx, cy + 14,
                                    text=f"Resuelto en {self.moves_count} movimientos (Mínimo posible: {self.min_moves})",
                                    fill="#11111b", font=("Segoe UI", 10))

    def on_canvas_click(self, event):
        if self.is_solving:
            return

        clicked_peg = self.get_peg_from_x(event.x)
        if not clicked_peg:
            return

        if self.selected_peg is None:
            # Seleccionar disco superior si la torre tiene discos
            if self.pegs[clicked_peg]:
                self.selected_peg = clicked_peg
                disk = self.pegs[clicked_peg][-1]
                self.lbl_status.config(
                    text=f"Disco {disk} levantado de Torre {clicked_peg}. Haz clic en la torre destino.",
                    fg="#f9e2af"
                )
                self.draw_scene()
        else:
            # Si hace clic en la misma torre, deseleccionar
            if self.selected_peg == clicked_peg:
                self.selected_peg = None
                self.lbl_status.config(text="Selección cancelada.", fg="#a6adc8")
                self.draw_scene()
            else:
                # Validar y mover
                src = self.selected_peg
                dst = clicked_peg
                moving_disk = self.pegs[src][-1]

                if self.pegs[dst] and self.pegs[dst][-1] < moving_disk:
                    self.lbl_status.config(
                        text=f"❌ Movimiento inválido: No puedes poner el disco {moving_disk} sobre el disco {self.pegs[dst][-1]}.",
                        fg="#f38ba8"
                    )
                    self.selected_peg = None
                    if winsound:
                        try: winsound.MessageBeep(winsound.MB_ICONHAND)
                        except Exception: pass
                    self.draw_scene()
                else:
                    # Movimiento válido
                    self.pegs[src].pop()
                    self.pegs[dst].append(moving_disk)
                    self.moves_count += 1
                    self.selected_peg = None
                    self.update_stats()
                    self.lbl_status.config(
                        text=f"✅ Movido disco {moving_disk} de Torre {src} a Torre {dst}.",
                        fg="#a6e3a1"
                    )
                    
                    # Si completó el juego
                    if len(self.pegs['C']) == self.num_disks:
                        if winsound:
                            try: winsound.MessageBeep(winsound.MB_OK)
                            except Exception: pass

                    self.draw_scene()

    def get_peg_from_x(self, x):
        pegs_x, _, _, _, w, _ = self.get_peg_geometry()
        col_w = (w * 0.72) / 3
        if x < col_w:
            return 'A'
        elif x < col_w * 2:
            return 'B'
        elif x < w * 0.75:
            return 'C'
        return None

    def toggle_auto_solve(self):
        if self.is_solving:
            self.cancel_solving = True
            self.lbl_status.config(text="Resolución automática pausada.", fg="#fab387")
            return

        # Si el tablero ya está en estado intermedio o completado, reiniciar para empezar desde A
        if len(self.pegs['C']) == self.num_disks or self.pegs['B'] or len(self.pegs['A']) != self.num_disks:
            self.reset_game()

        self.is_solving = True
        self.cancel_solving = False
        self.btn_solve.config(text="⏹ Detener", bg="#f38ba8", fg="#11111b")
        self.btn_sub.config(state=tk.DISABLED)
        self.btn_add.config(state=tk.DISABLED)

        # Generador de movimientos usando el algoritmo del usuario:
        moves_list = []

        def move(a, c):
            moves_list.append((a, c))

        def hanoi(n, a, b, c):
            if n == 0:
                return
            hanoi(n - 1, a, c, b)
            move(a, c)
            hanoi(n - 1, b, a, c)

        hanoi(self.num_disks, 'A', 'B', 'C')

        self.lbl_status.config(text="Ejecutando algoritmo recursivo de Hanói...", fg="#89dceb")
        self.execute_auto_moves(moves_list, 0)

    def execute_auto_moves(self, moves_list, index):
        if self.cancel_solving or index >= len(moves_list):
            self.is_solving = False
            self.active_code_line = None
            self.btn_solve.config(text="⚡ Resolver Solo", bg="#a6e3a1", fg="#11111b")
            self.btn_sub.config(state=tk.NORMAL)
            self.btn_add.config(state=tk.NORMAL)
            if index >= len(moves_list):
                self.lbl_status.config(text="✅ ¡Juego completado con éxito con el algoritmo recursivo!", fg="#a6e3a1")
                if winsound:
                    try: winsound.MessageBeep(winsound.MB_OK)
                    except Exception: pass
            self.draw_scene()
            return

        src, dst = moves_list[index]
        if self.pegs[src]:
            disk = self.pegs[src].pop()
            self.pegs[dst].append(disk)
            self.moves_count += 1
            self.update_stats()
            # Resaltar la línea move(a, c) en el algoritmo
            self.active_code_line = 3
            self.lbl_status.config(
                text=f"Paso {index + 1}/{len(moves_list)}: move('{src}', '{dst}') - Disco {disk} colocado en Torre {dst}",
                fg="#cdd6f4"
            )
            self.draw_scene()

        delay_ms = int(self.get_speed_delay() * 1000)
        self.root.after(delay_ms, lambda: self.execute_auto_moves(moves_list, index + 1))


if __name__ == "__main__":
    root = tk.Tk()
    app = HanoiGame(root)
    root.mainloop()
