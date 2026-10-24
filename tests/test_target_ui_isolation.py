"""Static safety guards for the unverified, advisory-only 81858-1 target UI."""
import ast
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class TargetUiIsolationTests(unittest.TestCase):
    def test_main_weighted_label_and_historical_real_loss_reference(self):
        layout = (ROOT / "desktop_layout.py").read_text(encoding="utf-8")
        fn = layout.split("    def update_actual_round_target(view):", 1)[1].split(
            "    app.update_actual_round_target=", 1)[0]
        self.assertIn("(0,'加权平均负：',app.sides['current']['average'])", layout)
        self.assertIn("view['state']['I']", fn)
        self.assertIn("view['state']['L']", fn)
        self.assertIn("cumulative_real_loss(view['state'])", fn)
        self.assertIn("历史累计真实净亏损", fn)
        self.assertNotIn("view['virtual']", fn)

    def test_target_edit_refreshes_actual_round_preview(self):
        layout = (ROOT / "desktop_layout.py").read_text(encoding="utf-8")
        fn = layout.split("    def update_target_preview(*_):", 1)[1].split("    app.expected_profit.trace_add(", 1)[0]
        self.assertGreaterEqual(fn.count("update_actual_round_target(app.view)"), 2)

    def test_actual_round_target_rejects_zero_and_subcent_inputs(self):
        layout = (ROOT / "desktop_layout.py").read_text(encoding="utf-8")
        fn = layout.split("    def update_actual_round_target(view):", 1)[1].split("    app.update_actual_round_target=", 1)[0]
        self.assertIn("scale_reference(app.expected_profit.get())", fn)
        self.assertLess(fn.index("scale_reference(app.expected_profit.get())"),
                        fn.index("recovery=minimum_recovery_stake("))

    def test_actual_round_preview_rejects_subcent_start_and_never_counts_virtual_loss(self):
        from types import SimpleNamespace
        from copy import deepcopy

        layout = (ROOT / "desktop_layout.py").read_text(encoding="utf-8")
        tree = ast.parse(layout)
        fn = next(node for node in ast.walk(tree)
                  if isinstance(node, ast.FunctionDef)
                  and node.name == "update_actual_round_target")
        class Variable:
            def __init__(self, value):
                self.value = value
            def get(self):
                return self.value
            def set(self, value):
                self.value = value

        app = SimpleNamespace(
            expected_profit=Variable("0.35"),
            target_actual_round=Variable("previous stale reference"),
        )
        namespace = {"app": app}
        standalone = ast.fix_missing_locations(ast.Module(body=[fn], type_ignores=[]))
        exec(compile(standalone, "desktop_layout.py", "exec"), namespace)
        view = {"state": {"I": "-10.00", "L": "-20.00"},
                "virtual": {"profit": "-100000.00", "target": "99999"}}
        before = deepcopy(view)
        update = namespace["update_actual_round_target"]

        update(view)
        self.assertIn("暂不可试算", app.target_actual_round.get())
        self.assertNotIn("最低回收注", app.target_actual_round.get())

        app.expected_profit.set("0.36")
        update(view)
        self.assertIn("历史累计真实净亏损：20.00", app.target_actual_round.get())
        # Each winning hand settles to cents: 1.07 * .95 -> 1.02.
        # Twenty such wins net .40 after the $20 loss; 1.06 nets only .20.
        # Therefore 1.07, rather than gross-only ceiling 1.08, is minimal.
        from decimal import Decimal, ROUND_HALF_UP
        def independently_settled_net(stake):
            return (Decimal(stake) * Decimal("0.95")).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP) * 20 - Decimal("20")
        self.assertEqual(independently_settled_net("1.07"), Decimal("0.40"))
        self.assertEqual(independently_settled_net("1.06"), Decimal("0.20"))
        self.assertIn("理论最低回收注：1.07", app.target_actual_round.get())
        self.assertIn("目标暂时无法达到", app.target_actual_round.get())
        self.assertIn("本目标参考上限：0.03", app.target_actual_round.get())
        self.assertNotIn("100000", app.target_actual_round.get())

        app.expected_profit.set("2000")
        update(view)
        self.assertIn("最低回收注：106.32", app.target_actual_round.get())
        self.assertIn("本目标参考上限：150.68", app.target_actual_round.get())
        self.assertNotIn("目标暂时无法达到", app.target_actual_round.get())
        self.assertEqual(view, before)

    def test_real_profit_source_matches_existing_account_display(self):
        layout = (ROOT / "desktop_layout.py").read_text(encoding="utf-8")
        app = (ROOT / "desktop_app.py").read_text(encoding="utf-8")
        preview = layout.split("    def update_actual_round_target(view):", 1)[1].split("    app.update_actual_round_target=", 1)[0]
        render = app.split("    def render(self,view):", 1)[1].split("    def live_calculation(self):", 1)[0]
        self.assertIn("view['state']['I']", preview)
        self.assertIn("账户回合实盈亏：'+str(s['I'])", render)
        self.assertIn("做盘虚拟盈亏：'+v['profit']", render)
        self.assertNotIn("v['profit']", preview)

    def test_actual_round_preview_reads_settled_profit_without_writing_ledger(self):
        layout = (ROOT / "desktop_layout.py").read_text(encoding="utf-8")
        app = (ROOT / "desktop_app.py").read_text(encoding="utf-8")
        trial = layout.split("    def update_actual_round_target(view):", 1)[1].split("    app.update_actual_round_target=", 1)[0]
        self.assertIn("view['state']['I']", trial)
        self.assertNotIn("view['virtual']", trial)
        self.assertNotIn("app.bet.set(", trial)
        self.assertIn("self.update_actual_round_target(view)", app)

    def test_expected_profit_only_written_in_layout(self):
        layout = (ROOT / "desktop_layout.py").read_text(encoding="utf-8")
        app = (ROOT / "desktop_app.py").read_text(encoding="utf-8")
        self.assertIn("app.expected_profit=tk.StringVar(value='')", layout)
        self.assertIn("app.expected_profit.trace_add('write',update_target_preview)", layout)
        self.assertNotIn("expected_profit", app)

    def test_preview_does_not_assign_real_bet(self):
        layout = (ROOT / "desktop_layout.py").read_text(encoding="utf-8")
        tree = ast.parse(layout)
        functions = [node for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]
        for name in ("update_target_preview", "set_verified_target_rows", "clear_target_rows"):
            fn = next(node for node in functions if node.name == name)
            src = ast.get_source_segment(layout, fn)
            self.assertNotIn("app.bet.set(", src)
            self.assertNotIn("controller.", src.lower())
            self.assertNotIn(".execute(", src.lower())

    def test_twenty_row_table_has_scrollbar(self):
        layout = (ROOT / "desktop_layout.py").read_text(encoding="utf-8")
        self.assertIn("target_scroll=ttk.Scrollbar(", layout)
        self.assertIn("target_rows.configure(yscrollcommand=target_scroll.set)", layout)
        self.assertIn("target_rows.configure(xscrollcommand=target_xscroll.set)", layout)
        self.assertIn("target_window.geometry('780x560')", layout)
        self.assertIn("range(1,21)", layout)


    def test_invalid_target_clears_stale_twenty_rows(self):
        layout = (ROOT / "desktop_layout.py").read_text(encoding="utf-8")
        tree = ast.parse(layout)
        fn = next(node for node in ast.walk(tree)
                  if isinstance(node, ast.FunctionDef) and node.name == "update_target_preview")
        source = ast.get_source_segment(layout, fn)
        self.assertIn("except (ValueError,ArithmeticError)", source)
        self.assertIn("clear_target_rows()", source)
        self.assertIn("app.target_verified_source=None", source)
        self.assertIn("source_approved=approved", source)
        self.assertIn("source_stakes,source_virtual,approved=app.target_verified_source", source)

    def test_unverified_virtual_increments_have_no_fake_amounts(self):
        layout = (ROOT / "desktop_layout.py").read_text(encoding="utf-8")
        trial = layout.split("    def show_trial_reference_rows():", 1)[1].split("    def clear_target_rows():", 1)[0]
        self.assertIn("'未核验（无金额）'", trial)
        self.assertIn("('virtual','本口输后新增',110)", layout)

    def test_trial_total_shows_sum_of_individually_rounded_stakes(self):
        layout = (ROOT / "desktop_layout.py").read_text(encoding="utf-8")
        trial = layout.split("    def show_trial_reference_rows():", 1)[1].split("    def clear_target_rows():", 1)[0]
        self.assertIn("cumulative=money(cumulative+stake)", trial)
        self.assertIn("当前假设全输累计 '+str(cumulative)", trial)
        self.assertIn("假设全输累计", layout)

    def test_trial_rows_rescale_on_target_change_and_clear_if_invalid(self):
        layout = (ROOT / "desktop_layout.py").read_text(encoding="utf-8")
        self.assertIn("trial_view_active=[False]", layout)
        self.assertIn("elif trial_view_active[0]:\n                show_trial_reference_rows()", layout)
        self.assertIn("trial_view_active[0]=False\n            clear_target_rows()", layout)

    def test_opening_unverified_trial_revokes_stale_approved_next_stake(self):
        from types import SimpleNamespace
        layout = (ROOT / "desktop_layout.py").read_text(encoding="utf-8")
        tree = ast.parse(layout)
        fn = next(node for node in ast.walk(tree)
                  if isinstance(node, ast.FunctionDef)
                  and node.name == "open_trial_reference_rows")
        class Variable:
            def __init__(self, value):
                self.value = value
            def set(self, value):
                self.value = value
            def get(self):
                return self.value
        app = SimpleNamespace(
            target_verified_source=("previous-approved-source",),
            target_next_stake=Variable("第2口参考下注：99.99"),
        )
        called = []
        namespace = {
            "app": app,
            "show_trial_reference_rows": lambda: called.append(
                (app.target_verified_source, app.target_next_stake.get())),
            "trial_view_active": [False],
            "clear_target_rows": lambda: None,
            "target_row_status": Variable(""),
        }
        standalone = ast.fix_missing_locations(ast.Module(body=[fn], type_ignores=[]))
        exec(compile(standalone, "desktop_layout.py", "exec"), namespace)
        namespace["open_trial_reference_rows"]()
        self.assertIsNone(app.target_verified_source)
        self.assertIn("待核验", app.target_next_stake.get())
        self.assertEqual(called, [(None, app.target_next_stake.get())])

    def test_trial_view_requires_explicit_click_and_never_approves_source(self):
        layout = (ROOT / "desktop_layout.py").read_text(encoding="utf-8")
        self.assertNotIn("command=open_trial_reference_rows", layout)
        self.assertIn("command=update_target_preview",layout)
        self.assertIn("app.rebuilt_plan_active=True",layout)
        self.assertIn("show_trial_reference_rows()", layout)
        self.assertIn("未经来源批准", layout)
        trial = layout.split("    def show_trial_reference_rows():", 1)[1].split("    def clear_target_rows():", 1)[0]
        self.assertNotIn("app.bet.set(", trial)
        self.assertNotIn("app.target_verified_source=", trial)

    def test_weighted_average_column_is_read_only_and_dynamic(self):
        layout = (ROOT / "desktop_layout.py").read_text(encoding="utf-8")
        self.assertIn("('weighted','下口净回收均额',120)", layout)
        self.assertIn("weighted_average_from_row(item,app.expected_profit.get())", layout)
        self.assertIn("('hand','stake','win_net','virtual','cumulative','loss','weighted','minimum')", layout)
        self.assertIn("minimum_recovery_stake(item.actual_loss_if_all_lost,app.expected_profit.get())", layout)

    def test_source_approval_survives_ui_and_ledger_rerender(self):
        layout = (ROOT / "desktop_layout.py").read_text(encoding="utf-8")
        app = (ROOT / "desktop_app.py").read_text(encoding="utf-8")
        self.assertIn("def set_verified_target_rows(reference_stakes,virtual_increments,*,source_approved=False)", layout)
        self.assertIn("source_approved=source_approved", layout)
        self.assertIn("app.target_verified_source=(tuple(reference_stakes),tuple(virtual_increments),source_approved)", layout)
        self.assertIn("source_approved=approved", app)

    def test_failed_validation_revokes_cached_approval(self):
        layout = (ROOT / "desktop_layout.py").read_text(encoding="utf-8")
        tree = ast.parse(layout)
        fn = next(node for node in ast.walk(tree)
                  if isinstance(node, ast.FunctionDef) and node.name == "set_verified_target_rows")
        source = ast.get_source_segment(layout, fn)
        self.assertIn("app.target_verified_source=None", source)
        self.assertIn("clear_target_rows()", source)

    def test_real_bp_record_refreshes_target_and_dynamic_preview_without_mutating_bet(self):
        from unittest.mock import Mock
        from desktop_app import Desktop

        class Variable:
            def __init__(self, value):
                self.value = value
            def get(self):
                return self.value
            def set(self, value):
                self.value = value

        fake = Mock()
        fake.controller = Mock()
        fake.bet = Variable("15")
        fake.manual = Variable(False)
        fake.tiers = {"current": [Variable(v) for v in ("30", "100", "200", "300")],
                      "history": [Variable(v) for v in ("30", "100", "200", "300")]}
        fake.render = Mock()
        fake.render_rows = Mock()
        fake.submit = lambda task, done, notice: done(task())
        fake.controller.record.return_value = {"state": {"G": 1, "I": "-15", "L": "-15"}}
        fake.controller.batch_rows.return_value = [("B",)]
        Desktop.record(fake, "P")
        fake.controller.record.assert_called_once_with("P", "15", False)
        fake.render.assert_called_once()
        fake.render_rows.assert_called_once()
        self.assertEqual(fake.bet.get(), "15")
        self.assertFalse(fake.manual.get())

        # render() is the real UI entry point: it refreshes the target
        # from settled state, then recomputes tier-based live previews.
        app = (ROOT / "desktop_app.py").read_text(encoding="utf-8")
        render = app.split("    def render(self,view):", 1)[1].split(
            "    def live_calculation(self):", 1)[0]
        self.assertIn("self.update_actual_round_target(view)", render)
        self.assertIn("self.suppress_live=False;self.live_calculation()", render)
        live = app.split("    def live_calculation(self):", 1)[1].split(
            "    def ", 1)[0]
        self.assertIn("data=interval(state,values,side=='current')", live)
        self.assertIn("p=preview(state,", live)

    def test_target_change_never_modifies_original_dynamic_tiers_or_bet(self):
        from decimal import Decimal
        from twenty_hand_target import minimum_recovery_stake, scale_reference

        # Target arithmetic must remain independent of the original strategy.
        # Use a representative strategy state, and ensure the target functions
        # do not mutate it or any editable tier amounts.
        state = {"G": 20, "H": 8, "F": -4, "I": "-458.15",
                 "S": 20, "J": 8, "K": -4, "L": "-458.15"}
        tiers = [Decimal("30"), Decimal("100"), Decimal("200"), Decimal("300")]
        original_state = state.copy()
        original_tiers = tiers[:]
        for target in ("1061.85", "2000", "2123.70"):
            info = scale_reference(target)
            self.assertGreater(minimum_recovery_stake("458.15", info["target"]), 0)
            self.assertEqual(state, original_state)
            self.assertEqual(tiers, original_tiers)

        layout = (ROOT / "desktop_layout.py").read_text(encoding="utf-8")
        preview = layout.split("    def update_target_preview(*_):", 1)[1].split(
            "    app.expected_profit.trace_add(", 1)[0]
        self.assertNotIn("app.bet.set(", preview)
        self.assertNotIn("app.tiers[", preview)
        self.assertNotIn("controller.", preview)
        self.assertNotIn("app.direction.set(", preview)

    def test_unverified_trial_updates_current_hand_on_round_progress_without_account_write(self):
        from types import SimpleNamespace
        from copy import deepcopy

        layout=(ROOT / "desktop_layout.py").read_text(encoding="utf-8")
        app_text=(ROOT / "desktop_app.py").read_text(encoding="utf-8")
        tree=ast.parse(layout)
        trial=next(node for node in ast.walk(tree)
                   if isinstance(node,ast.FunctionDef) and node.name=="show_trial_reference_rows")
        class Variable:
            def __init__(self,value=""):
                self.value=value
            def get(self):return self.value
            def set(self,value):self.value=value
        class Grid:
            def __init__(self):self.rows={}
            def item(self,key,values):
                self.rows[key]=values
        view={"state":{"G":0,"S":2501,"I":"-30","L":"-100"},"virtual":{"target":"1234"}}
        before=deepcopy(view)
        app=SimpleNamespace(view=view,expected_profit=Variable("1061.85"),
            target_next_stake=Variable(""),bet=Variable("37"),target_verified_source=None)
        cells=Grid()
        namespace={"app":app,"target_rows":cells,
                   "target_row_status":Variable(),"trial_view_active":[False]}
        fn_ast=ast.fix_missing_locations(ast.Module(body=[trial],type_ignores=[]))
        exec(compile(fn_ast,"desktop_layout.py","exec"),namespace)
        run=namespace["show_trial_reference_rows"]
        run()
        self.assertEqual(len(cells.rows),20)
        self.assertIn("第1口试算：15.00",app.target_next_stake.get())
        self.assertIn("待核验",app.target_next_stake.get())
        app.view["state"]["G"]=3
        run()
        self.assertIn("第4口试算：16.96",app.target_next_stake.get())
        app.view["state"]["G"]=20
        run()
        self.assertIn("已结束",app.target_next_stake.get())
        self.assertEqual(app.bet.get(),"37")
        self.assertEqual({k:v for k,v in app.view.items() if k!="state"},
                         {k:v for k,v in before.items() if k!="state"})
        self.assertEqual(app.view["state"]["L"],before["state"]["L"])
        self.assertIn("app.refresh_trial_reference_rows=refresh_trial_reference_rows",layout)
        self.assertIn("ttk.Label(goal_panel,textvariable=app.target_next_stake)",layout)
        self.assertIn("self.refresh_trial_reference_rows()",app_text)
        self.assertNotIn("self.bet.set(",app_text.split("def render(self,view):",1)[1].split("def live_calculation",1)[0])

    def test_single_target_entry_has_requested_label(self):
        layout = (ROOT / "desktop_layout.py").read_text(encoding="utf-8")
        self.assertIn("ttk.Label(goal_panel,text='预盈：'", layout)
        self.assertEqual(layout.count("textvariable=app.expected_profit"), 1)


if __name__ == "__main__":
    unittest.main()
