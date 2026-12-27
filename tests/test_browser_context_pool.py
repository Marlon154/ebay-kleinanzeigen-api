"""The context pool must keep moving once every context is in use."""

import asyncio

from utils.browser import OptimizedPlaywrightManager


class FakeContext:
    pages = ()

    async def route(self, pattern, handler):
        pass

    async def clear_cookies(self):
        pass

    async def close(self):
        pass


class FakeBrowser:
    async def new_context(self, user_agent):
        return FakeContext()


async def test_waiting_for_a_context_does_not_block_its_release():
    manager = OptimizedPlaywrightManager(max_contexts=2)
    manager._browser = FakeBrowser()
    held = [await manager.get_context() for _ in range(2)]

    waiter = asyncio.create_task(manager.get_context())
    await asyncio.sleep(0.05)  # let the waiter reach the limit
    assert not waiter.done()

    # Used to deadlock: the waiter slept while holding the pool lock.
    await asyncio.wait_for(manager.release_context(held[0]), timeout=2)
    assert await asyncio.wait_for(waiter, timeout=2) is held[0]
