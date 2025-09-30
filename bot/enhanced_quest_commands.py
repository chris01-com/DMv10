import discord
from discord.ext import commands
from discord import app_commands
from typing import Optional, List
import logging

logger = logging.getLogger(__name__)

class EnhancedQuestCommands(commands.Cog):
    """Commands for enhanced quest features"""
    
    def __init__(self, bot):
        self.bot = bot
    
    @app_commands.command(name="enhanced_search", description="Advanced quest search with multiple filters")
    @app_commands.describe(
        query="Search text (title, description, requirements, rewards)",
        rank="Quest difficulty rank",
        category="Quest category",
        creator="Quest creator (mention user)",
        min_reward="Minimum reward points",
        max_reward="Maximum reward points"
    )
    async def search_quests(
        self, 
        interaction: discord.Interaction,
        query: Optional[str] = None,
        rank: Optional[str] = None,
        category: Optional[str] = None,
        creator: Optional[discord.Member] = None,
        min_reward: Optional[int] = None,
        max_reward: Optional[int] = None
    ):
        """Search for quests with advanced filters"""
        await interaction.response.defer()
        
        try:
            search_params = {}
            if query:
                search_params['query'] = query
            if rank:
                search_params['rank'] = rank
            if category:
                search_params['category'] = category
            if creator:
                search_params['creator_id'] = creator.id
            if min_reward:
                search_params['min_reward'] = min_reward
            if max_reward:
                search_params['max_reward'] = max_reward
            
            results = await self.bot.quest_search_system.search_quests(
                interaction.guild_id, **search_params
            )
            
            if not results:
                await interaction.followup.send("🔍 No quests found matching your criteria.")
                return
            
            embed = discord.Embed(
                title="🔍 Quest Search Results",
                description=f"Found {len(results)} quest(s)",
                color=discord.Color.blue()
            )
            
            for i, quest in enumerate(results[:10]):  # Limit to 10 results
                embed.add_field(
                    name=f"{quest.title} ({quest.rank})",
                    value=f"**ID:** {quest.quest_id}\n**Creator:** <@{quest.creator_id}>\n**Reward:** {quest.reward}",
                    inline=False
                )
            
            if len(results) > 10:
                embed.add_field(
                    name="📋 More Results",
                    value=f"Showing first 10 of {len(results)} results. Refine your search for fewer results.",
                    inline=False
                )
            
            await interaction.followup.send(embed=embed)
            
        except Exception as e:
            logger.error(f"Search quests error: {e}")
            await interaction.followup.send("❌ Error searching quests. Please try again.")
    
    @app_commands.command(name="recommend_quests", description="Get AI-powered quest recommendations")
    @app_commands.describe(limit="Number of recommendations (max 10)")
    async def quest_recommendations(self, interaction: discord.Interaction, limit: Optional[int] = 5):
        """Get personalized quest recommendations"""
        await interaction.response.defer()
        
        try:
            if limit and (limit < 1 or limit > 10):
                limit = 5
            elif not limit:
                limit = 5
            
            recommendations = await self.bot.quest_recommendation_system.get_personalized_recommendations(
                interaction.user.id, interaction.guild_id, limit
            )
            
            if not recommendations:
                await interaction.followup.send("🎯 No recommendations available. Complete some quests first to get personalized suggestions!")
                return
            
            embed = discord.Embed(
                title="🎯 Quest Recommendations",
                description=f"Personalized suggestions for {interaction.user.display_name}",
                color=discord.Color.green()
            )
            
            for quest, reason, score in recommendations:
                confidence = "🔥" if score > 0.8 else "⭐" if score > 0.6 else "💡"
                embed.add_field(
                    name=f"{confidence} {quest.title} ({quest.rank})",
                    value=f"**Reason:** {reason}\n**ID:** {quest.quest_id}\n**Reward:** {quest.reward}",
                    inline=False
                )
            
            await interaction.followup.send(embed=embed)
            
        except Exception as e:
            logger.error(f"Quest recommendations error: {e}")
            await interaction.followup.send("❌ Error getting recommendations. Please try again.")
    


async def setup(bot):
    await bot.add_cog(EnhancedQuestCommands(bot))