package com.ornateblocks.block;

import com.ornateblocks.OrnateBlocksMod;
import net.fabricmc.fabric.api.item.v1.FabricItemSettings;
import net.fabricmc.fabric.api.itemgroup.v1.FabricItemGroup;
import net.fabricmc.fabric.api.object.builder.v1.block.FabricBlockSettings;
import net.minecraft.block.Block;
import net.minecraft.block.Blocks;
import net.minecraft.item.BlockItem;
import net.minecraft.item.ItemGroup;
import net.minecraft.item.ItemStack;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.sound.BlockSoundGroup;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;

import java.util.ArrayList;
import java.util.List;

public class ModBlocks {
    public static final int TOTAL_STYLES = 730;
    public static final List<Block> ALL_BLOCKS = new ArrayList<>();
    public static final List<Block> GLASS_BLOCKS = new ArrayList<>();

    public static void registerAll() {
        for (int i = 1; i <= TOTAL_STYLES; i++) {
            String base = String.format("style_%03d", i);
            registerBlock(base + "_tile", new Block(FabricBlockSettings.copyOf(Blocks.WHITE_WOOL).strength(1.2f).sounds(BlockSoundGroup.WOOL)));
            registerBlock(base + "_frieze", new Block(FabricBlockSettings.copyOf(Blocks.WHITE_WOOL).strength(1.2f).sounds(BlockSoundGroup.WOOL)));
            registerBlock(base + "_plinth", new Block(FabricBlockSettings.copyOf(Blocks.WHITE_WOOL).strength(1.2f).sounds(BlockSoundGroup.WOOL)));
        }

        ItemGroup group = FabricItemGroup.builder()
                .icon(() -> new ItemStack(ALL_BLOCKS.get(0)))
                .displayName(Text.translatable("itemGroup.ornateblocks.main"))
                .entries((displayContext, entries) -> {
                    for (Block block : ALL_BLOCKS) {
                        entries.add(block);
                    }
                })
                .build();

        Registry.register(Registries.ITEM_GROUP, new Identifier(OrnateBlocksMod.MOD_ID, "main"), group);
    }

    private static Block registerBlock(String name, Block block) {
        Identifier id = new Identifier(OrnateBlocksMod.MOD_ID, name);
        Registry.register(Registries.BLOCK, id, block);
        Registry.register(Registries.ITEM, id, new BlockItem(block, new FabricItemSettings()));
        ALL_BLOCKS.add(block);
        return block;
    }
}
