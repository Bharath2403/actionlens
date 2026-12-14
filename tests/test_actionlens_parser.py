"""Unit tests for the ActionLens offline multimodal parser and sensor context engine."""

import unittest

from prototype.actionlens_parser import (
    SensorSnapshot,
    evaluate_sensor_state,
    fuse_capture_to_action,
)


class ActionLensParserTests(unittest.TestCase):
    def test_fuses_ocr_and_voice_into_calendar_and_email_automations(self) -> None:
        item = fuse_capture_to_action(
            ocr_text="Submit quarterly budget\nConfirm vendor quotes",
            voice_text="Schedule 45 minutes by Friday and draft an email to Alex",
        )
        self.assertEqual(item.title, "Submit quarterly budget")
        self.assertEqual(item.due_hint, "friday")
        self.assertEqual(item.duration_minutes, 45)
        by_kind = {a.kind: a for a in item.automations}
        self.assertIn("calendar_event", by_kind)
        self.assertIn("email_draft", by_kind)
        self.assertEqual(by_kind["email_draft"].payload["to"], "Alex")

    def test_location_trigger_and_flip_to_focus_modes(self) -> None:
        desk_task = fuse_capture_to_action(
            ocr_text="Finish architecture diagram",
            voice_text="Schedule 1 hour tomorrow",
        )
        campus_task = fuse_capture_to_action(
            ocr_text="Pick up lab badge",
            voice_text="Remind me when I reach campus",
        )

        arrival = evaluate_sensor_state(
            SensorSnapshot(activity="walking", location_name="campus"),
            [desk_task, campus_task],
        )
        self.assertEqual(arrival.mode, "location_trigger")
        self.assertEqual(arrival.visible_tasks, ["Pick up lab badge"])

        focus = evaluate_sensor_state(
            SensorSnapshot(activity="stationary", phone_face_down=True),
            [desk_task, campus_task],
        )
        self.assertEqual(focus.mode, "flip_to_focus")
        self.assertEqual(focus.focus_task_title, "Finish architecture diagram")

    def test_walking_mode_filters_to_on_the_go_tasks(self) -> None:
        desk_task = fuse_capture_to_action("Write full proposal", "Schedule 2 hours")
        quick_task = fuse_capture_to_action("Call Sara", "Quick call while walking")

        decision = evaluate_sensor_state(
            SensorSnapshot(activity="walking"),
            [desk_task, quick_task],
        )
        self.assertEqual(decision.mode, "on_the_go_voice")
        self.assertEqual(decision.visible_tasks, ["Call Sara"])


if __name__ == "__main__":
    unittest.main()
