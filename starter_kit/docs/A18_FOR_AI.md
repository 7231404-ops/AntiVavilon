# A18 SOVEREIGN CONTOUR: GUIDELINES FOR AI AGENTS
1. **$PREFIX/tmp over /tmp**: Android 11+ enforces strict W^X / permission policies; never rely on global `/tmp`.
2. **JSONDecodeError is Fatal**: Corrupted rules are indistinguishable from an attack. Treat parser errors as `Exit 1` (BLOCK).
3. **Key Isolation**: Keep secrets in environment files (`.control_channel.env`) with permission mask `600`, never hardcoded in source.
4. **Vector 0+0=1**: A system is either self-verifying and fault-tolerant or vulnerable to state rollback.
