import json
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path
from unittest.mock import patch

from aiohttp import web
import client


class ClientTest(unittest.IsolatedAsyncioTestCase):
    async def test_pilot(self):
        async def sample(req):
            return web.Response(text="# TYPE vllm:num_preemptions counter\n"
                                     "vllm:num_preemptions_total 0\n"
                                     "vllm:num_requests_running 1\n")

        async def infer(req):
            data = await req.json()
            self.assertEqual(data["seed"], 51)
            msg = json.dumps(dict(label="unrelated", evidence="Different targets"))
            return web.json_response(dict(usage=dict(prompt_tokens=5, completion_tokens=2),
                choices=[dict(finish_reason="stop", message=dict(content=msg))]))

        app = web.Application()
        app.router.add_get("/metrics", sample)
        app.router.add_post("/v1/chat/completions", infer)
        runner = web.AppRunner(app)
        await runner.setup()
        self.addAsyncCleanup(runner.cleanup)
        await web.TCPSite(runner, "127.0.0.1", 0).start()
        rows = [dict(pair_id=i, training_problem="a", benchmark_problem="b",
                     benchmark_answer="c") for i in range(40)]
        with tempfile.TemporaryDirectory() as d, patch.object(client, "timing", return_value=rows), \
             patch.object(client, "gpu", return_value=["GPU-test, 45, 600, 40"]):
            out = Path(d)/"results"
            await client.run(Namespace(family="qwen", reference=None, out=out, port=runner.addresses[0][1],
                                       concurrency=4))
            stats = json.loads((out/"metrics.json").read_text())
            self.assertEqual(stats["valid"], 8)
            self.assertEqual(stats["num_preemptions_total"], 0)
            self.assertEqual(stats["gpu_util_pct"]["peak"], 45)


class FamilyTest(unittest.TestCase):
    def test_requests(self):
        from client import family_request
        from study import request
        row = dict(training_problem="a", benchmark_problem="b", benchmark_answer="c")
        base = request(row, 51)
        self.assertEqual(family_request(row, 51, "qwen"), base)
        gemma = family_request(row, 51, "gemma")
        oss = family_request(row, 51, "gptoss")
        for body in (gemma, oss):
            for key in ("messages", "structured_outputs", "seed", "max_tokens"):
                self.assertEqual(body[key], base[key])
        self.assertTrue(gemma["chat_template_kwargs"]["enable_thinking"])
        self.assertEqual(gemma["top_k"], 64)
        self.assertEqual(oss["reasoning_effort"], "low")
        self.assertNotIn("chat_template_kwargs", oss)
