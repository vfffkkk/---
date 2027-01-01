package com.ornateblocks;

import com.ornateblocks.block.ModBlocks;
import net.fabricmc.api.ModInitializer;

public class OrnateBlocksMod implements ModInitializer {
    public static final String MOD_ID = "ornateblocks";

    @Override
    public void onInitialize() {
        ModBlocks.registerAll();
    }
}
