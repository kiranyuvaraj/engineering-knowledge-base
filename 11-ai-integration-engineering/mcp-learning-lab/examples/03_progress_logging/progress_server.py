"""
Exercise 2 - server -> client communication during a tool call.
A tool can send LOG messages and PROGRESS updates back while it is still running.
"""
import asyncio
from fastmcp import FastMCP, Context

mcp = FastMCP("LongTask")


@mcp.tool
async def process_files(count: int, ctx: Context) -> str:
    """Pretend to process `count` files, reporting progress as we go."""
    await ctx.info(f"Starting to process {count} files")
    for i in range(1, count + 1):
        await asyncio.sleep(0.4)
        await ctx.report_progress(progress=i, total=count)
        await ctx.debug(f"finished file {i}")
    await ctx.warning("Done, but this is a demo warning")
    return f"Processed {count} files"


if __name__ == "__main__":
    mcp.run()
