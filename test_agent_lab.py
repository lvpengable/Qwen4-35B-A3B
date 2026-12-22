"""离线测试。无需运行模型，使用模拟消息检查程序的控制逻辑。"""
import json
import unittest
from unittest.mock import Mock, patch

from agent_lab import agent, execute, rag, retrieve, stock


def call(name, item, number=1):
    args = json.dumps({"item": item}, ensure_ascii=False)
    return {"role": "assistant", "tool_calls": [{
        "id": f"c{number}", "type": "function",
        "function": {"name": name, "arguments": args}}]}


class LabTests(unittest.TestCase):
    def test_available(self):
        self.assertIn("252 瓶", stock("矿泉水"))
        self.assertIn("15 个", stock("鼠标"))

    def test_unknown_is_not_zero(self):
        self.assertIn("未找到", stock("咖啡"))

    def test_sources(self):
        self.assertIn("[R1]", retrieve("矿泉水补多少？"))
        self.assertNotIn("[R2]", retrieve("矿泉水补多少？"))

    @patch("agent_lab.chat")
    def test_no_evidence(self, chat):
        self.assertIn("没有匹配资料", rag("咖啡规则"))
        chat.assert_not_called()

    def test_reject_write(self):
        with self.assertRaises(ValueError):
            execute("place_order", {"item": "矿泉水"})

    def test_bad_args(self):
        for bad in ({}, {"item": 5}, {"item": "茶", "qty": 7}, {"item": " "}):
            with self.assertRaises(ValueError):
                execute("get_stock", bad)

    def test_repeated_call(self):
        with self.assertRaisesRegex(ValueError, "重复"):
            agent("查库存", ask=Mock(return_value=call("get_stock", "鼠标")))

    def test_round_limit(self):
        steps = [call("get_stock", str(i), i) for i in range(4)]
        with self.assertRaisesRegex(ValueError, "四轮"):
            agent("查库存", ask=Mock(side_effect=steps))

    def test_feedback(self):
        model = Mock(side_effect=[call("get_stock", "矿泉水"),
                                  call("get_rule", "矿泉水", 2),
                                  {"content": "模拟答案"}])
        self.assertEqual(agent("查矿泉水", ask=model), "模拟答案")
        history = model.call_args.args[0]
        outputs = [m for m in history if m["role"] == "tool"]
        self.assertEqual([m["tool_call_id"] for m in outputs], ["c1", "c2"])
        self.assertIn("252", outputs[0]["content"])
        self.assertIn("R1", outputs[1]["content"])


if __name__ == "__main__":
    unittest.main()
